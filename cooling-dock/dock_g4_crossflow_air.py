"""Same fan/fin P-Q assumptions as ring intake, with actual opposed side inlet/section geometry. Not CFD or measurement."""
import argparse,json,math
from pathlib import Path
from dock_g4_ring_air import fan,CFM,rho,mu

def solve(lane,audit,cd,psu_drop,k_path):
 psu=lane=='PSU';n=1 if psu else 2;width=55 if psu else 110;h=(56 if psu else 61)*.001
 gap=.00217;pitch=.00245;depth=.0185;diam=2*gap*h/(gap+h)
 inlet=audit['true_inlet'][lane]['projected_open_mm2'];section=min(v for k,v in audit['mechanical_void_sections_mm2'].items() if k.startswith(lane+'_'))
 def dp(q):
  vel=lambda a:q*CFM/(a*1e-6)
  v=vel(width*1000*h*gap/pitch);re=max(rho*v*diam/mu,1e-9);f=max(96/re,.3164*re**-.25)
  loss=5.5*vel(n*math.pi*(27.5**2-17.5**2))**2+(11+f*depth/diam)*v*v+(vel(inlet)/cd)**2+k_path*vel(section)**2
  return .5*rho*loss+(psu_drop*(q/23)**2 if psu else 0.)
 a,b=0.,53.*n
 for _ in range(60):
  m=(a+b)/2
  if fan(m/n)>dp(m):a=m
  else:b=m
 return (a+b)/2

def main(audit,ring):
 cases={}
 for cd in (.55,.65,.75):
  q={k:solve(k,audit,cd,90,1) for k in ('PSU','COND')};q['total']=sum(q.values());old=ring['case_by_bore_Cd'][str(cd)]['CFM'];cases[str(cd)]={'CFM':q,'relative_ring_pct':{k:100*(q[k]/old[k]-1) for k in q}}
 psu={str(d):solve('PSU',audit,.65,d,1) for d in [0,40,90,160,250]}
 return dict(status='illustrative pressure screening only',assumptions='Same 48V 100% PWM fans, old fin geometry/duct losses. Side slot Cd 0.55..0.75. 1K based on minimum sampled free section, PSU hypothetical 90Pa@23CFM; actual upright flow through PSU components not known. No filter or leak. Real PSU airflow requirement includes characterized 50mm clearance and fan normal to board, not satisfied by this study.',inlet={k:v['projected_open_mm2'] for k,v in audit['true_inlet'].items()},minimum_sampled_section_mm2={k:min(v for h,v in audit['mechanical_void_sections_mm2'].items() if h.startswith(k+'_')) for k in ('PSU','COND')},case_by_slot_Cd=cases,psu_CFM_by_assumed_drop_Pa_at23CFM=psu,meanwell_23CFM_actual_qualified=False,thermal_qualified=False)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('audit',type=Path);ap.add_argument('ring',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();r=main(json.loads(a.audit.read_text()),json.loads(a.ring.read_text()));a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
