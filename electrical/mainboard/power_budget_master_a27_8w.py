"""Actual A25/A27 physical-resistance screen for 12x8 W SSD and CPU 30 W.
Read verified prior PCB resistance solutions; recalculate nonlinear constant-power
host source current and per-drive R losses. No hardware qualification.
"""
from pathlib import Path
import itertools,json,math
R=Path(__file__).resolve().parent
A=json.loads((R/'a27-master-power-budget.json').read_text())
B=json.loads((R/'../../storage/pcb/m2-a25-power-budget.json').read_text())
CPU_W=30.;DRIVE_W=8.;V_SOCKET_MIN=3.135;ETA=.92;RON=.045
I=DRIVE_W/V_SOCKET_MIN;SW_LOSS=I*I*RON
BRANCH=[]
for d in B['branch_screen']:
    old_i=d['load_A_at_7W_3p135V']
    rt=d['actual_parallel_route_drop_V']/old_i
    rp=d['estimated_plane_drop_V']/old_i
    drop=I*(RON+rt+rp)
    v=B['feedback_dc_min_V']-drop-d['other_drop_allowance_V']
    BRANCH.append(dict(disk=d['disk'],hot_efuse_loss_W=SW_LOSS,route_resistance_ohm=rt,
                       plane_effective_resistance_ohm_at_full_load=rp,route_and_plane_loss_W=I*I*(rt+rp),
                       socket_worst_screen_V=v,passes_socket_min=v>=V_SOCKET_MIN,
                       passes_min_current_ability=I<=B['branch_threshold_screen_min_A_assuming_15percent_and_1percent_R']))
# Each active disk uses pessimistic full-four-drive effective plane loss.
# For partial load this is a conservative loss allocation, not a new mesh solve.
# 25 mV allowance is kept in socket voltage screen and not counted as known R.
def layer_budget(voltage,series_r,disks,include_route_plane=True):
    if not disks:return {'active_disks':[],'local_load_W':0.0,'input_A':0.0,'source_W':0.0,'local_input_V':voltage}
    local=sum(DRIVE_W+b['hot_efuse_loss_W']+ (b['route_and_plane_loss_W'] if include_route_plane else 0)
              for b in BRANCH if b['disk'] in disks)/ETA
    discriminant=voltage**2-4*series_r*local
    if discriminant<0:return {'active_disks':list(disks),'local_load_W':local,'input_A':None,'source_W':None,'local_input_V':None}
    # Numerically stable smaller physical root of V*I - R*I^2 = P_load.
    q=2*local/(voltage+math.sqrt(discriminant))
    return {'active_disks':list(disks),'local_load_W':local,'input_A':q,'source_W':voltage*q,'local_input_V':voltage-q*series_r}
def full(voltage,rows,with_route):
    layers=[layer_budget(voltage,d['assumed_series_ohm'],(1,2,3,4),with_route) for d in rows]
    amps=sum(d['input_A'] for d in layers);watts=amps*voltage
    return dict(source_V=voltage,layers=layers,source_A=amps,source_W=watts,
                CPU30W_plus_storage_source_W_excludes_master_losses_and_other=watts+CPU_W,
                illustrative_90pct_master_input_plus_CPU30W_W=watts/.9+CPU_W,
                peak_A_48V_worst_ripple_screen=amps+A['A27']['stress_screen'][3]['ripple_pp_A']/2,
                passes_master_5p5_A=amps<=5.5,
                all_host_efuse_3p235A_min_screen_passes=all(d['input_A']<=3.235 for d in layers))
def subset_bound(voltage,rows,budget_w):
    choices=[list(itertools.chain.from_iterable(itertools.combinations(range(1,5),n) for n in range(5))) for _ in rows]
    each=[[layer_budget(voltage,r['assumed_series_ohm'],q,True) for q in c] for r,c in zip(rows,choices)]
    agg={}
    for t in itertools.product(*each):
        n=sum(len(k['active_disks']) for k in t)
        W=sum(k['source_W'] for k in t);Ain=sum(k['input_A'] for k in t)
        d=agg.setdefault(n,{'minimum_source_W':math.inf,'maximum_source_W':0.,'config_at_minimum':None,'config_at_maximum':None})
        if W<d['minimum_source_W']:d.update(minimum_source_W=W,config_at_minimum=[k['active_disks'] for k in t])
        if W>d['maximum_source_W']:d.update(maximum_source_W=W,config_at_maximum=[k['active_disks'] for k in t])
    # Hypothetical budget only; current actual branch and master remain unqualified.
    return {'budget_W':budget_w,'master_limit_W':voltage*5.5,'effective_budget_W':min(budget_w,voltage*5.5),
            'best_packable_count_if_all_other_electrical_qualified':max(n for n,d in agg.items() if d['minimum_source_W']<=min(budget_w,voltage*5.5)),
            'count_guaranteed_by_budget_across_all_slot_placements_only':max(n for n,d in agg.items() if d['maximum_source_W']<=min(budget_w,voltage*5.5)),
            'per_count':agg}
out={'CPU_W':CPU_W,'disk_W':DRIVE_W,'storage_disk_count':12,'per_disk_A_at_3p135V':I,'per_disk_hot_efuse_loss_W':SW_LOSS,
     'branch_min_current_screen_A':B['branch_threshold_screen_min_A_assuming_15percent_and_1percent_R'],
     'branch_max_current_screen_A':B['branch_threshold_screen_max_A_assuming_15percent_and_1percent_R'],
     'branch_screen':BRANCH,'actual_branch_admission_qualified':False,'actual_master_admission_qualified':False,
     'same_A27_basis_full_load':[],'extra_route_plane_loss_sensitivity_full_load':[],'hypothetical_partial':[]}
for s in A['supply_power_screen']:
    v=s['source_V'];rows=s['layers']
    out['same_A27_basis_full_load'].append(full(v,rows,False));out['extra_route_plane_loss_sensitivity_full_load'].append(full(v,rows,True))
    # CPU 30W fixed; 10W other system and 10W safety reserve illustrative.
    bat=(100-CPU_W-10-10)*.90;ac=(240-CPU_W-10-10)*.90
    out['hypothetical_partial'].append({'source_V':v,'battery_100W_30W_CPU_10W_other_10W_reserve_90pct':subset_bound(v,rows,bat),
                                        'EPR_240W_30W_CPU_10W_other_10W_reserve_90pct':subset_bound(v,rows,ac)})
print(json.dumps(out,indent=2))
