"""CPU30W/SSD8W admission model. No EC pins, firmware, or actual permission.
The current A27 hardware and A25 branch qualification are false.
"""
from dataclasses import replace
from pathlib import Path
import math,json
from power_policy_a27 import Inputs,storage_budget
H=Path(__file__).resolve().parent
a=json.loads((H/'a27-master-power-budget.json').read_text())
b=json.loads((H/'a27-master-power-budget-8w.json').read_text())
# Full four-drive plane effective resistance from prior actual mesh is used
# per active disk; 25mV uncertainty allowance is voltage-only, not a known loss.
local_w={d['disk']:(8+d['hot_efuse_loss_W']+d['route_and_plane_loss_W'])/.92 for d in b['branch_screen']}
source_r={x['source_V']:{d['layer']:d['assumed_series_ohm'] for d in x['layers']} for x in a['supply_power_screen']}
def branch_current(V,layer,slots):
    if not 11.4<=V<=12.0 or layer not in (1,2,3) or any(n not in local_w for n in slots) or len(set(slots))!=len(slots):
        return math.inf
    # Use larger measured-screen series resistance of both endpoints for
    # intermediate source voltage, instead of interpolating new measurements.
    r=max(source_r[11.4][layer],source_r[12.0][layer])
    p=sum(local_w[n] for n in slots)
    q=V*V-4*r*p
    return math.inf if q<0 else 2*p/(V+math.sqrt(q))
def admit_8w(i,active_by_layer,requested,measured_layer_A,previous_start_stable,
              branch_current_qualified=False,branch_voltage_qualified=False,host_layer_qualified=False):
    if not all((previous_start_stable,branch_current_qualified,branch_voltage_qualified,host_layer_qualified)):
        return False
    if i.reserved_cpu_and_system_W<30 or i.safety_reserve_W<0:
        return False
    budget=storage_budget(i)
    if budget<=0 or set(active_by_layer)!={1,2,3} or set(measured_layer_A)!={1,2,3}:
        return False
    if not all(math.isfinite(v) and v>=0 for v in measured_layer_A.values()):return False
    layer,slot=requested
    if layer not in active_by_layer or slot not in local_w or slot in active_by_layer[layer]:return False
    before={k:tuple(v) for k,v in active_by_layer.items()}
    after=before.copy();after[layer]=before[layer]+(slot,)
    prev={k:branch_current(i.storage_source_V,k,v) for k,v in before.items()}
    new={k:branch_current(i.storage_source_V,k,v) for k,v in after.items()}
    if not all(math.isfinite(x) for x in (*prev.values(),*new.values())):return False
    # 3.0A per layer is an engineering cap below the approximately 3.235A
    # preliminary host eFuse lower screen. Measured current always wins.
    guard={k:max(prev[k],measured_layer_A[k])+(new[k]-prev[k]) for k in new}
    return max(guard.values())<=3.0 and sum(guard.values())<=5.5 and i.storage_source_V*sum(guard.values())<=budget
