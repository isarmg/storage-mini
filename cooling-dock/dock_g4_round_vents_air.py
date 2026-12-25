"""Same P-Q geometry sensitivity; round openings at both ends, not measured or CFD."""
import argparse,json,math
from pathlib import Path
from dock_g4_ring_air import fan,CFM,rho,mu

def solve(lane,areas,section,cd,psu_drop=90):
 psu=lane=='PSU';n=1 if psu else 2;width=55 if psu else 110;h=(56 if psu else 61)*.001;gap=.00217;pitch=.00245;depth=.0185;diam=2*gap*h/(gap+h)
 A=areas['LEFT_'+lane];B=areas['RIGHT_'+lane]
 def dp(q):
  v=lambda a:q*CFM/(a*1e-6);vv=v(width*1000*h*gap/pitch);re=max(rho*vv*diam/mu,1e-9);f=max(96/re,.3164*re**-.25)
  loss=5.5*v(n*math.pi*(27.5**2-17.5**2))**2+(11+f*depth/diam)*vv**2+(v(A)/cd)**2+(v(B)/cd)**2+v(section)**2
  return .5*rho*loss+(psu_drop*(q/23)**2 if psu else 0.)
 a,b=0.,53.*n
 for _ in range(60):
  m=(a+b)/2
  if fan(m/n)>dp(m):a=m
  else:b=m
 return (a+b)/2

def main(audit,old_audit,oldair):
 A=audit['open_normal_bore_area_mm2'];sections={k:min(v for h,v in old_audit['mechanical_void_sections_mm2'].items() if h.startswith(k+'_')) for k in ('PSU','COND')};cases={}
 for cd in (.55,.65,.75):
  q={k:solve(k,A,sections[k],cd) for k in ('PSU','COND')};q['total']=sum(q.values());previous=oldair['case_by_slot_Cd'][str(cd)]['CFM'];cases[str(cd)]={'CFM':q,'change_from_prior_slot_pct':{k:100*(q[k]/previous[k]-1) for k in q}}
 return dict(status='assumed loss coefficient P-Q screening only',actual_normal_bore_area_mm2=A,prior_unchanged_device_and_duct_cross_section_assumption_mm2=sections,case_by_Cd=cases,assumptions='Same 48V 100%PWM fan graph and fin bank as prior slot study, Cd .55/.65/.75 on BOTH perforated sides, previous fin/duct K retained, added right aperture pressure drop conservative, 90Pa PSU loss at23CFM. New service block positions and local bypass not calibrated, prior sampled upstream cross section retained solely as pressure screening assumption; no measured airflow/CFD, actual fan loading and safety not qualified.',PSU_23_CFM_qualified=False,thermal_qualified=False)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('audit',type=Path);ap.add_argument('previous_audit',type=Path);ap.add_argument('previous_air',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();r=main(json.loads(a.audit.read_text()),json.loads(a.previous_audit.read_text()),json.loads(a.previous_air.read_text()));a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
