'use strict';
// Current SM128-L50 steady-state screening: no refrigerant circuit or hardware control.
// All effective conductances, loss budgets and surface margins are hypotheses to measure.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const design=JSON.parse(fs.readFileSync(path.join(__dirname,'..','design.json'),'utf8'));
assert.equal(design.platform,'SM128-L50');
assert.deepEqual(design.outer_mm,[128,128,50]);
assert.equal(design.shell_wall_mm,2);
const stack=design.stack_bottom_to_top_mm;
assert.equal(Object.values(stack).reduce((a,b)=>a+b),46);
assert.equal(stack.lower_vapor_chamber,3);assert.equal(stack.upper_vapor_chamber,3);
const M=design.alternative_drive_boards.m2;
assert.equal(M.layers,2);assert.equal(M.slots_each,5);
const N=M.slots_each, CAP=200;
const nodes=['cpu','pcb','system_nvme','battery','vc_lower','ssd_lower','carrier_lower','vc_upper','ssd_upper','carrier_upper','lid','shell'];
const goals={cpu:85,pcb:80,system_nvme:70,ssd_lower:70,ssd_upper:70,battery:45};
const profiles={
 weak:{cpuVC:3,driveFacePer:0.6,vcEdge:0.4,carrierVC:0.6,pcbVC:0.35,sysPCB:0.5,sysVC:0.35,pcbBatt:0.12,battShell:0.2,lidShell:0.3,shellAmb:0.25,lidAmb:0.10,dock:10},
 nominal:{cpuVC:5,driveFacePer:1.2,vcEdge:1.1,carrierVC:1.4,pcbVC:0.7,sysPCB:0.8,sysVC:0.7,pcbBatt:0.07,battShell:0.4,lidShell:0.8,shellAmb:0.45,lidAmb:0.15,dock:20},
 strong:{cpuVC:8,driveFacePer:2,vcEdge:2.5,carrierVC:2.5,pcbVC:1.3,sysPCB:1.4,sysVC:1.2,pcbBatt:0.04,battShell:0.7,lidShell:1.5,shellAmb:0.9,lidAmb:0.25,dock:35}
};
const efficiencies={systemRail:.95,driveBuck:.92,sourceToBus:.94};
const auxW=3;
const humidityUncertainty={ambientC:.5,rhPct:3,coldMeasurementC:1,dewMarginC:3};
function satRatio(t){return Math.exp(17.62*t/(243.12+t))}
function dew(t,rh){
 if(!(t>=0&&t<=50&&rh>0&&rh<=100))throw RangeError('screen domain');
 const z=Math.log(rh/100)+17.62*t/(243.12+t);return 243.12*z/(17.62-z)
}
function coldPolicy(t,rh){
 const u=humidityUncertainty;
 const hi=dew(t+u.ambientC,Math.min(100,rh+u.rhPct));
 return {dewC:dew(t,rh),upperDewC:hi,lowerAllowedSetpointC:hi+u.dewMarginC+u.coldMeasurementC,
 setpointC:Math.max(10,hi+u.dewMarginC+u.coldMeasurementC),
 nominal10CmaxRH:100*satRatio(10-u.dewMarginC)/satRatio(t),
 guarded10CmaxIndicatedRH:Math.max(0,100*satRatio(10-u.dewMarginC-u.coldMeasurementC)/satRatio(t+u.ambientC)-u.rhPct)};
}
function budget(p){
 const fixed=p.cpu+p.board+p.sysNvme;
 const disk=(p.lowerEach+p.upperEach)*N;
 const systemIn=fixed/efficiencies.systemRail, driveIn=disk/efficiencies.driveBuck;
 const bus=systemIn+driveIn+auxW, source=bus/efficiencies.sourceToBus;
 return {fixed, disk, systemIn, driveIn, bus, source, fixedLoss:systemIn-fixed,
 driveLoss:driveIn-disk, frontLoss:source-bus, batteryHeat:p.packHeat};
}
function gauss(K,v){
 const a=K.map((r,i)=>[...r,v[i]]), n=v.length;
 for(let k=0;k<n;k++){
  let j=k;for(let i=k+1;i<n;i++)if(Math.abs(a[i][k])>Math.abs(a[j][k]))j=i;
  [a[k],a[j]]=[a[j],a[k]];if(Math.abs(a[k][k])<1e-12)throw Error('singular');
  for(let i=k+1;i<n;i++){const f=a[i][k]/a[k][k];for(let l=k;l<=n;l++)a[i][l]-=f*a[k][l]}
 }
 const x=Array(n).fill(0);for(let i=n-1;i>=0;i--){let s=a[i][n];for(let j=i+1;j<n;j++)s-=a[i][j]*x[j];x[i]=s/a[i][i]}return x
}
function solve(p,g,amb,rh){
 const cap=p.dockW, b=budget(p), n=nodes.length, ix=x=>nodes.indexOf(x);
 assert(cap>=0&&cap<=CAP);
 const K=Array.from({length:n},()=>Array(n).fill(0)), E=Array(n).fill(0), H=Array(n).fill(0);
 function link(x,y,c){let i=ix(x),j=ix(y);assert(c>0);K[i][i]+=c;K[j][j]+=c;K[i][j]-=c;K[j][i]-=c;}
 link('cpu','vc_lower',g.cpuVC);link('pcb','vc_lower',g.pcbVC);
 link('system_nvme','vc_lower',g.sysVC);link('system_nvme','pcb',g.sysPCB);
 // Current 3mm/6mm/3mm/6mm/2mm stack; SSD tier has two thermal contacts.
 link('ssd_lower','vc_lower',N*g.driveFacePer);link('ssd_lower','vc_upper',N*g.driveFacePer);
 link('ssd_upper','vc_upper',N*g.driveFacePer);link('ssd_upper','lid',N*g.driveFacePer);
 link('carrier_lower','vc_lower',g.carrierVC);link('carrier_upper','vc_upper',g.carrierVC);
 link('vc_lower','shell',g.vcEdge);link('vc_upper','shell',g.vcEdge);link('lid','shell',g.lidShell);
 link('pcb','battery',g.pcbBatt);link('battery','shell',g.battShell);
 if(g.lowerVcLid>0)link('vc_lower','lid',g.lowerVcLid); // hypothetical independent metal heat bridge
 E[ix('shell')]=g.shellAmb;E[ix('lid')]=g.lidAmb;
 E[ix('battery')]=g.battAmbient??0; // hypothetical separate battery-to-room heat path; absent in baseline
 for(let i=0;i<n;i++)K[i][i]+=E[i];
 H[ix('cpu')]=p.cpu;H[ix('system_nvme')]=p.sysNvme;
 H[ix('pcb')]=p.board+b.fixedLoss+b.frontLoss+auxW;
 H[ix('battery')]=p.packHeat;H[ix('ssd_lower')]=N*p.lowerEach;H[ix('ssd_upper')]=N*p.upperEach;
 H[ix('carrier_lower')]=N*p.lowerEach*(1/efficiencies.driveBuck-1);
 H[ix('carrier_upper')]=N*p.upperEach*(1/efficiencies.driveBuck-1);
 const cold=coldPolicy(amb,rh), l=ix('lid'), v=H.map((w,i)=>w+E[i]*amb);
 let T=gauss(K,v), q=0, mode='off';
 if(cap>0&&T[l]>cold.setpointC){
  const K2=K.map(r=>[...r]), v2=[...v];K2[l][l]+=g.dock;v2[l]+=g.dock*cold.setpointC;
  T=gauss(K2,v2);q=g.dock*(T[l]-cold.setpointC);mode='contact';
  if(q>cap){const v3=[...v];v3[l]-=cap;T=gauss(K,v3);q=cap;mode='capacity_limited'}
 }
 const heat=H.reduce((a,b)=>a+b,0), ambient=E.reduce((a,e,i)=>a+e*(T[i]-amb),0);
 assert(Math.abs(heat-b.source-p.packHeat)<1e-8&&Math.abs(heat-ambient-q)<1e-7);
 assert(q>=-1e-8&&q<=cap+1e-8);
 const temps=Object.fromEntries(nodes.map((k,i)=>[k,T[i]]));
 const thermalScreen=Object.entries(goals).every(([k,t])=>temps[k]<=t);
 const powerScreen=b.source<=p.sourceCap+1e-8;
 return {budget:b,cold,capW:cap,mode,dockW:q,ambientW:ambient,balanceW:heat-ambient-q,
 temperaturesC:temps,thermalScreen,powerScreen,outsideLinearRange:Math.max(...T)>100};
}
const loads={
 external_30W_ten_7W:{cpu:30,board:15,sysNvme:4,lowerEach:7,upperEach:7,packHeat:.25,dockW:200,sourceCap:240},
 external_54W_ten_7W:{cpu:54,board:15,sysNvme:4,lowerEach:7,upperEach:7,packHeat:.25,dockW:200,sourceCap:240},
 external_54W_ten_12W_stress:{cpu:54,board:18,sysNvme:5,lowerEach:12,upperEach:12,packHeat:.25,dockW:200,sourceCap:240},
 battery_30W_no_dock:{cpu:30,board:15,sysNvme:4,lowerEach:3.6,upperEach:3.6,packHeat:2,dockW:0,sourceCap:100},
 battery_15W_no_dock:{cpu:15,board:10,sysNvme:2,lowerEach:1,upperEach:1,packHeat:1,dockW:0,sourceCap:70},
 battery_30W_dock_powered:{cpu:30,board:15,sysNvme:4,lowerEach:3.6,upperEach:3.6,packHeat:2,dockW:200,sourceCap:100},
};
function diskLimits(p,g,amb,rh){
 const p0={...p,lowerEach:0,upperEach:0};
 const fixed=budget(p0).source;
 const powerOnly=Math.max(0,(p.sourceCap-fixed)*efficiencies.sourceToBus*efficiencies.driveBuck/(2*N));
 function valid(x){const o=solve({...p0,lowerEach:x,upperEach:x},g,amb,rh);return o.thermalScreen&&o.powerScreen}
 if(!valid(0))return {powerOnlyWEach:powerOnly,thermalAndPowerWEach:null,noDiskAlreadyFails:true};
 let lo=0,hi=powerOnly;
 if(valid(hi))lo=hi;
 else for(let i=0;i<45;i++){let x=(lo+hi)/2;if(valid(x))lo=x;else hi=x}
 assert(valid(lo));return {powerOnlyWEach:powerOnly,thermalAndPowerWEach:lo,noDiskAlreadyFails:false}
}
function main(){
 const scenarios=[];
 for(const [name,p] of Object.entries(loads))for(const [profile,g] of Object.entries(profiles))
 for(const amb of [25,35,40])for(const rh of [35,55,75]){
  const s=solve(p,g,amb,rh);
  scenarios.push({name,profile,amb,rh,...s,limits:diskLimits(p,g,amb,rh)});
 }
 const get=(name,profile='nominal',amb=35,rh=55)=>scenarios.find(s=>s.name===name&&s.profile===profile&&s.amb===amb&&s.rh===rh);
 assert.equal(scenarios.length,162);
 assert.equal(get('battery_30W_no_dock').dockW,0);
 assert(get('battery_30W_dock_powered').dockW>0);
 assert(get('external_30W_ten_7W').budget.source>115);
 assert(get('external_54W_ten_12W_stress').budget.source>get('external_54W_ten_7W').budget.source);
 assert(get('external_54W_ten_7W').cold.setpointC<get('external_54W_ten_7W','nominal',35,75).cold.setpointC);
 assert(get('external_30W_ten_7W','weak').temperaturesC.cpu>get('external_30W_ten_7W','strong').temperaturesC.cpu);
 assert.equal(coldPolicy(35,75).setpointC>10,true);
 assert(coldPolicy(25,55).guarded10CmaxIndicatedRH<55);
 const limited=solve({...loads.external_54W_ten_12W_stress,dockW:20},profiles.nominal,35,55);
 assert.equal(limited.mode,'capacity_limited');assert.equal(limited.dockW,20);
 // Sensitivity of separately required heat paths, not a claim that those paths fit.
 const pathStudy=[];
 for(const name of ['external_30W_ten_7W','external_54W_ten_7W','battery_30W_dock_powered','battery_30W_no_dock'])
 for(const rh of [55,75])for(const bridge of [0,1,3,6])for(const batteryG of [0,.25,.5,1,2]){
  const x=solve(loads[name],{...profiles.nominal,lowerVcLid:bridge,battAmbient:batteryG},35,rh);
  pathStudy.push({name,rh,lowerVcLid_W_per_K:bridge,independentBatteryAmbient_W_per_K:batteryG,
  dockW:x.dockW,screen:x.thermalScreen&&x.powerScreen,temperaturesC:x.temperaturesC,outsideLinearRange:x.outsideLinearRange});
 }
 const k=pathStudy.filter(a=>a.name==='external_30W_ten_7W'&&a.rh===55&&a.independentBatteryAmbient_W_per_K===1);
 assert(k[3].temperaturesC.cpu<k[0].temperaturesC.cpu);
 assert(pathStudy.some(x=>x.screen));
 return {platform:design.platform,designStackMm:stack,driveSlots:2*N,interfaceHypotheses:profiles,efficiencies,auxW,humidityUncertainty,
 goals,loads,scenarios,hypotheticalPathStudy:pathStudy,validation:{scenarioCount:scenarios.length,pathStudyCount:pathStudy.length,steadyEnergyBalanceAll:true,staticRegressionChecks:13,limitSearchPerScenario:true}};
}
if(require.main===module)console.log(JSON.stringify(main(),null,2));
module.exports={solve,budget,coldPolicy,diskLimits,loads,profiles};
