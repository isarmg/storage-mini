"""Same-fan G4 old/new pressure screen; assumed K/Cd, not measured."""
import argparse,json,math
from pathlib import Path
curve=[(0,600),(10,457),(20,328),(23,302),(25,294),(30,290),(35,263),(40,208),(45,129),(50,49),(53,0)]
CFM=.00047194745;rho=1.127;mu=1.92e-5

def fan(q):
 for (a,b),(c,d) in zip(curve,curve[1:]):
  if a<=q<=c:return b+(d-b)*(q-a)/(c-a)
 return 0.

def solve(lane,audit,cd=None):
 psu=lane=='PSU';n=1 if psu else 2;width=55 if psu else 110;h=(56 if psu else 61)*.001
 gap=.00217;pitch=.00245;depth=.0185;diam=2*gap*h/(gap+h)
 old=(3388 if psu else 7449)*.65
 net=audit['open_bore_net_mm2'][lane];sum_net=sum(audit['open_bore_net_mm2'].values())
 def dp(q):
  vel=lambda a:q*CFM/(a*1e-6)
  v=vel(width*1000*h*gap/pitch);re=max(rho*v*diam/mu,1e-9)
  f=max(96/re,.3164*re**-.25)
  loss=5.5*vel(n*math.pi*(27.5**2-17.5**2))**2+(11+f*depth/diam)*v*v
  if cd is None:loss+=1.8*vel(old)**2
  else:
   # Cd already includes contraction through true bore area; avoid multiplying net area by .65 again.
   loss+=(vel(net)/cd)**2+vel(audit['conservative_foot_shadow_entry_mm2']*net/sum_net)**2
   if psu:loss+=1.0*vel(audit['psu_plenum_y75_section_mm2'])**2+1.0*vel(audit['psu_rear_turn_slot_z30_mm2'])**2
  return .5*rho*loss+(90*(q/23)**2 if psu else 0.)
 a,b=0.,53.*n
 for _ in range(60):
  m=(a+b)/2
  if fan(m/n)>dp(m):a=m
  else:b=m
 return (a+b)/2

def main(audit):
 old={k:solve(k,audit) for k in ('PSU','COND')};old['total']=sum(old.values());cases={}
 for cd in (.55,.65,.75):
  q={k:solve(k,audit,cd) for k in ('PSU','COND')};q['total']=sum(q.values())
  cases[str(cd)]={'CFM':q,'change_pct':{k:100*(q[k]/old[k]-1) for k in q}}
 return dict(status='assumption sensitivity only, not measured or CFD',fan_curve_url='https://publish.sanyodenki.com/library/books/San_Ace_E/book/data/San_Ace_E.pdf#page=88',fan_curve_CFM_Pa=curve,old_assumed_effective_floor_mm2={'PSU':3388*.65,'COND':7449*.65},old_CFM=old,new_actual_net_mm2=audit['open_bore_net_mm2'],case_by_bore_Cd=cases,assumptions='Same fans at 48V full PWM, ambient hot density 1.127kg/m3, original fin/duct K values, 90Pa PSU drop at 23CFM, old effective floor factor 65%, new true bore Cd 0.55–0.75, added 1K per desk entrance and PSU 11mm underplenum/rear turn. Outer access allocated by net bore fraction. No filters, leaks, floor proximity spatial CFD, motor-control measurements or exchanger heat-transfer qualification.')
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('audit',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();r=main(json.loads(a.audit.read_text()));a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
