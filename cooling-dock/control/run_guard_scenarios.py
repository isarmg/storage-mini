"""Numerical bench screening of dry-use interlock; no real compressor control."""
import csv,json,sys
from dataclasses import asdict
from math import exp
from pathlib import Path
from dewpoint_guard import *

def rh_from_dew(t,d):
    return 100*exp(17.62*d/(243.12+d)-17.62*t/(243.12+t))

cases=[
 ('steady_25c_25rh',25,25,25,0,4,10,1),
 ('hot_35c_55rh',35,55,55,0,4,10,1),
 ('slow_bounded_rise',25,25,40,.03,4,10,1),
 ('sudden_humidity_step',25,25,75,None,4,10,1),
 ('fast_rise_10s_lag',25,25,70,.3,10,10,1),
 ('slow_but_20s_lag_not_qualified',25,25,45,.03,20,20,1),
]
def sim(case):
    name,ta,rh0,rh1,slew,tau0,tau1,_=case
    d0=dewpoint(ta,rh0);d1=dewpoint(ta,rh1)
    rh=[rh0,rh0]
    g=Guard()
    temp=ta
    last_command=False; stop_at=None; prev_temp=temp
    first_run=None;first_fault=None;true_min_margin=100.;first_wet=None; rows=[]
    for t in range(601):
        # Step/ramp begins after cooldown stabilizes; no dewpoint fit.
        elapsed=max(0,t-320)
        if slew is None: real_d=d1 if t>320 else d0
        else:real_d=min(d1,d0+slew*elapsed)
        rr=rh_from_dew(ta,real_d)
        rh=[rr+(p-rr)*exp(-1/tau) for p,tau in zip(rh,(tau0,tau1))]
        # Worst-sign nominal sensor errors exercised; placed-surface bias 1 C.
        a={k:Air(ta-.5,max(5,h-3),t,t+1) for k,h in zip(AIR_IDS,rh)}
        s={k:Surface(temp+1+offset,t,t+1) for k,offset in zip(SURFACE_IDS,[.5,.2,0])}
        d=g.step(Frame(t,a,s,configuration_ok=True,cooling_request=True,fans_ok=True,condenser_ok=True,dock_present=True,dry_detector_ok=True,hw_watchdog_ok=True))
        if d.compressor_permit and first_run is None:first_run=t
        if g.latched and first_fault is None:first_fault=t
        if last_command and not d.compressor_permit:stop_at=t
        # A 0.5 C post-cut coast over 3 s is assumed, not validated.
        if d.compressor_permit:
            target=d.setpoint_c if d.setpoint_c is not None else ta
            # No implicit heat input or active reheat; toward higher target by passive warming only.
            if temp>target:temp=max(target,temp-.12)
            else:temp=min(ta,target,temp+.03) if temp<ta else temp
        elif stop_at is not None and t<stop_at+3:
            temp-=.5/3
        else:
            temp=min(ta,temp+.03) if temp<ta else temp
        last_command=d.compressor_permit
        true_margin=min(prev_temp,temp)-real_d
        prev_temp=temp
        true_min_margin=min(true_min_margin,true_margin)
        if true_margin<0 and first_wet is None:first_wet=t
        rows.append({'case':name,'time_s':t,'real_air_rh':round(rr,6),'measured_rh_inlet':round(a['inlet'].rh,6),'measured_rh_interface':round(a['interface'].rh,6),'real_dew_c':round(real_d,6),'real_surface_c':round(temp,6),'computed_floor_c':None if d.floor_c is None else round(d.floor_c,6),'screened_setpoint_c':None if d.setpoint_c is None else round(d.setpoint_c,6),'permit':d.compressor_permit,'state':d.state,'true_margin_c':round(true_margin,6)})
    return {'case':name,'true_dew_start_c':round(d0,6),'true_dew_end_c':round(d1,6),'first_run_s':first_run,'first_fault_s':first_fault,'first_condensation_risk_s':first_wet,'true_min_margin_c':round(true_min_margin,6),'qualified_environment':slew is not None and slew<=DEW_SLEW_MAX and max(tau0,tau1)<=AIR_LAG_MAX},rows

def main(out):
    out.mkdir(parents=True,exist_ok=True)
    rr=[sim(x) for x in cases]
    data={'type':'synthetic engineering screen, no real hardware','dynamic_reserve_c':DYNAMIC_CLEARANCE,'steady_floor_c':[],'scenarios':[x[0] for x in rr]}
    for ta in [20,25,30,35,40]:
        for rh in [20,35,55,75]:
            hi=dewpoint(ta+T_AIR_ERR,rh+RH_ERR)
            floor=round(max(10,hi+STATIC_CLEARANCE+DYNAMIC_CLEARANCE+SURFACE_ERR+START_HYST),4)
            data['steady_floor_c'].append({'ambient_c':ta,'rh_pct':rh,'command_c_at_least':floor})
    with (out/'guard-scenario-results.json').open('w') as f:json.dump(data,f,indent=2);f.write('\n')
    rows=[v for item in rr for v in item[1]]
    with (out/'guard-scenario-timeseries.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps(data,indent=2))
if __name__=='__main__':main(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent)
