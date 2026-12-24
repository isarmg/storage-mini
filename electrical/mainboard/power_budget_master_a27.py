"""Actual filled-plane resistance and complete 12 V system power screen.
Run system Python with pcbnew, NumPy/SciPy/Matplotlib. No qualification claim.
"""
from pathlib import Path
import math,json
import pcbnew as p,numpy as np
from matplotlib.path import Path as P
from scipy import sparse
from scipy.sparse.linalg import spsolve
R=Path(__file__).resolve().parent;b=p.LoadBoard(str(R/'SM128-mainboard.kicad_pcb'))
def pp(z):return tuple(round(p.ToMM(q)-75,6) for q in z)
rho=.017241*(1+.00393*60)/1000 # assumed 80C
I=3.0 # bounded engineering screen, not maximum hardware current
geo={}
for z in b.Zones():
 if (z.GetNetname(),z.GetLayer()) not in [('TRAY12_SRC',p.In4_Cu),('TRAY12_SRC',p.In6_Cu),('GND',p.In8_Cu),('GND',p.B_Cu),('BUCK12_PRE_SHUNT',p.In3_Cu),('BUCK12_PRE_SHUNT',p.In5_Cu)]:continue
 q=z.GetFilledPolysList(z.GetLayer());polys=[]
 for k in range(q.OutlineCount()):
  def pts(c):return [pp(c.CPoint(i)) for i in range(c.PointCount())]
  polys.append({'outer':pts(q.COutline(k)),'holes':[pts(q.CHole(k,j)) for j in range(q.HoleCount(k))]})
 geo[str(z.GetLayer())]={'net':z.GetNetname(),'area_mm2':q.Area()/1e12,'polygons':polys}
for n in ('TRAY12_SRC','GND','BUCK12_PRE_SHUNT'):geo[n+'_vias']=[pp(t.GetPosition()) for t in b.GetTracks() if isinstance(t,p.PCB_VIA) and t.GetNetname()==n]
(R/'a27-master-plane-geometry.json').write_text(json.dumps(geo,separators=(',',':'))+'\n')

def solve(cell,net,ls,sources,sinks):
 x=np.arange(29+cell/2,49,cell) if net=='BUCK12_PRE_SHUNT' else np.arange(-56+cell/2,56,cell);y=np.arange(18+cell/2,36,cell) if net=='BUCK12_PRE_SHUNT' else np.arange(-55+cell/2,37,cell);X,Y=np.meshgrid(x,y,indexing='ij');q=np.column_stack((X.ravel(),Y.ravel()))
 grids=[];off=0
 for layer,t in ls:
  mask=np.zeros(len(q),bool)
  for outer in geo[str(layer)]['polygons']:
   i=P(outer['outer']).contains_points(q)
   for h in outer['holes']:i&=~P(h).contains_points(q)
   mask|=i
  m=mask.reshape(X.shape);ids=np.full(m.shape,-1,int);ids[m]=np.arange(m.sum())+off;off+=int(m.sum());grids.append((m,ids,t))
 def nodes(coord,k,r=.46):
  m,ids,_=grids[k];return ids[m&(np.hypot(X-coord[0],Y-coord[1])<=r)]
 def ns(coords):return np.unique(np.concatenate([nodes(q,k) for q in coords for k in range(len(ls))]))
 src=ns(sources);sk=[ns(q) for q in sinks];assert len(src)>0 and all(len(z)>0 for z in sk)
 ri=[];ci=[];va=[]
 for m,ids,t in grids:
  g=t/rho
  for a,c in ((ids[:-1,:],ids[1:,:]),(ids[:,:-1],ids[:,1:])):
   valid=(a>=0)&(c>=0);u=a[valid];v=c[valid];ri.extend([u,v]);ci.extend([v,u]);va.extend([np.full(len(u),g)]*2)
 for q in geo[net+'_vias']:
  a,c=nodes(q,0),nodes(q,1)
  if len(a) and len(c):ri.append(np.array([a[len(a)//2],c[len(c)//2]]));ci.append(np.array([c[len(c)//2],a[len(a)//2]]));va.append(np.array([1000.,1000.]))
 A=sparse.csr_matrix((np.concatenate(va),(np.concatenate(ri),np.concatenate(ci))),shape=(off,off));_,lab=sparse.csgraph.connected_components(A,directed=False);good=np.isin(lab,np.unique(lab[src]));assert all(good[z].all() for z in sk)
 rhs=np.zeros(off)
 for q in sk:rhs[q]-=I/len(q)
 L=sparse.diags(np.asarray(A.sum(axis=1)).ravel())-A;k=good.copy();k[src]=False;v=np.zeros(off);v[k]=spsolve(L[k,:][:,k],rhs[k]);assert np.isfinite(v).all()
 return {'mesh_mm':cell,'cells':off,'excluded_island_cells':int((~good).sum()),'drop_V_by_layer':[float(-np.mean(v[s])) for s in sk],'max_drop_V':float(-v.min())}
src=[(50.5,34.7),(51.5,34.7),(52.5,34.7),(53.5,34.7)]
ins=[[(x-.25,y-2),(x-.25,y-2.8)] for x,y in [(-39,-37.7),(39,-32),(38,-48.75)]]
gsrc=[(46.55,10.85),(47.45,13.15),(47.45,10.85),(44.55,14.15),(46.55,12),(42.4,9.6),(47.45,12),(46.55,13.15)]
gins=[[(-43.14,-36.65),(-42.24,-36.65)],[(43.14,-33),(42.24,-33)],[(36.14,-42),(37.04,-42)]]
res={'cold_side_plane_screen':[solve(c,'BUCK12_PRE_SHUNT',[(p.In3_Cu,.018),(p.In5_Cu,.018)],[(30.15,21.7),(30.15,22.9),(30.15,24.1)],[[(45.2,34.65),(46.2,34.65),(47.2,34.65)]]) for c in (.25,.125)],'status':'engineering_screen_not_powerup_qualified','assumed_plane_temperature_C':80,'copper_thickness_mm':{'In4':.018,'In6':.018,'In8':.018,'B':.035},'screen_current_A_each':I,'source_plane_screen':[solve(c,'TRAY12_SRC',[(p.In4_Cu,.018),(p.In6_Cu,.018)],src,ins) for c in (.5,.25)],'return_plane_screen':[solve(c,'GND',[(p.In8_Cu,.018),(p.B_Cu,.035)],gsrc,gins) for c in (.5,.25)]}
# Original 3.3V branch loss from A25; cable/connector assumptions only.
base=json.load(open(R/'../../storage/pcb/m2-a25-power-budget.json'));P=base['three_layer_input_W_incl_hot_branch_switch_loss_92pct_assumption']/3
# 2 connector interfaces x 2 contacts, stress rating 40mΩ/contact; estimated 22AWG 0.20m per conductor at 80C.
Rwire=.0535*.4*(1+.00393*60);Rcontacts=.16;Rswitch=.045*2;Rfpc=(.017241*(1+.00393*60)*100/(1000*1.65*.07))*2
# Put actual source and return plane losses into a per-layer equivalent at 3A.
sc=[]
for V in (12,11.4):
 row=[]
 for n,(s,g) in enumerate(zip(res['source_plane_screen'][-1]['drop_V_by_layer'],res['return_plane_screen'][-1]['drop_V_by_layer']),1):
  r=Rwire+Rcontacts+Rswitch+Rfpc+(s+g)/I+.025 # extra trace/land/via/shunt engineering reserve
  a=(V-math.sqrt(V*V-4*r*P))/(2*r);row.append({'layer':n,'load_W_at_buck_input':P,'assumed_series_ohm':r,'input_A':a,'input_source_W':V*a,'buck_input_V':V-a*r})
 sc.append({'source_V':V,'layers':row,'total_12V_source_W':sum(z['input_source_W'] for z in row),'CPU_not_included':True})
res.update({'wire_AWG22_loop_ohm_0p4m_80C_est':Rwire,'connector_4contact_40mOhm_each_screen_ohm':Rcontacts,'two_efuse_hot_max_ohm':Rswitch,'power_flex_1p65mm_70um_100mm_each_conductor_loop_est_ohm':Rfpc,'supply_power_screen':sc,'host_L5_48to12V_worst_L_minus20_ripple_A_pp':12*(1-12/48)/(396300*6.8e-6*.8),'host_RS1_5mOhm_min_ideal_peak_trip_A':.049/.00505,'A25_board_unchanged':True,'capacitors_dc_bias_and_harness_thermal_qualified':False})
res['host_12V_min_peak_current_at_three_layer_11p4V_A']=sum(z['input_A'] for z in sc[1]['layers'])+res['host_L5_48to12V_worst_L_minus20_ripple_A_pp']/2
# Extended engineering screen: ±1% RT + additional 10% frequency margin is
# an explicit scenario, not a guaranteed oscillator spec at 54.9k.
from power_policy_a27 import Inputs,storage_budget
freq=1e9/(53+45*54.9*1.01)*.9
Leff=6.8e-6*.8*.8
Rshmax=.005*1.01*(1+110e-6*75)
Rshmin=.005*.99*(1-110e-6*75)
peak_min=(.049-.002)/Rshmax
peak_max=(.073+.002)/Rshmin
r=[]
for vin in (20,26.4,28.8,48,60):
 d=12/vin;delta=12*(1-d)/(freq*Leff);i=5.5
 rms=math.sqrt(i*i+delta*delta/12)
 r.append(dict(vin_V=vin,conservative_L_uH=Leff*1e6,ripple_pp_A=delta,peak_A=i+delta/2,
             margin_to_min_trip_A=peak_min-i-delta/2,L5_rms_A=rms,L5_copper_W_100C_screen=rms*rms*.024*(1+.00393*75),
             shunt_W_100C_screen=rms*rms*Rshmax,input_cap_ac_rms_A_screen=math.sqrt(d*(i*i+delta*delta/12)-(d*i)**2),
             high_side_Ron_loss_4p5V_25C_screen_W=rms*rms*.025*d,low_side_Ron_loss_4p5V_25C_screen_W=rms*rms*.011*(1-d),
             high_side_switch_overlap_W_at_20ns_screen=.5*vin*i*20e-9*396300,short_current_overshoot_65ns_typ_only_A=vin/Leff*65e-9))
res['A27']={'L5':'Bourns SRP1238A-6R8M','L5_max_DCR_25C_ohm':.024,'L5_Irms_A_typ_40C':9,'L5_Isat_A_typ_20percent':18,'f_min_scenario_Hz':freq,'shunt_TCR_bound_ppm_C':110,'shunt_temp_screen_C':100,'reserved_sense_error_V':.002,'min_trip_A_screen':peak_min,'max_trip_A_screen':peak_max,'screen_storage_limit_A':5.5,'stress_screen':r,
'three_layer_48V_to_12V_at_low_bus_peak_A_screen':sum(x['input_A'] for x in sc[1]['layers'])+r[3]['ripple_pp_A']/2,
'storage_source_W_cap_at_11p4V':5.5*11.4,
'example_100W_with_45W_CPU_plus_system_10W_reserve_90pct_storage_W':storage_budget(Inputs(True,True,True,True,False,100,45,10,11.4)),
'heat_and_mosfet_gate_and_dynamic_not_qualified':True,'current_software_hardware_qualified_false_admission_W':storage_budget(Inputs(True,True,False,True,False,100,45,10,11.4))}
print(json.dumps(res,indent=2))
