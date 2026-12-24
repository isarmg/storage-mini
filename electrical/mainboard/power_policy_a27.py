"""Conservative storage admission screen, not firmware and not permission to power hardware."""
from dataclasses import dataclass
import math
@dataclass(frozen=True)
class Inputs:
    source_verified: bool
    thermal_telemetry_valid: bool
    hardware_power_qualified: bool
    master_pgood: bool
    fault_latched: bool
    source_budget_W: float
    reserved_cpu_and_system_W: float
    safety_reserve_W: float
    storage_source_V: float
    efficiency_floor: float=0.90
    max_storage_A: float=5.5

def storage_budget(i):
    if not all((i.source_verified,i.thermal_telemetry_valid,i.hardware_power_qualified,i.master_pgood)) or i.fault_latched:
        return 0.0
    if not all(math.isfinite(v) for v in (i.source_budget_W,i.reserved_cpu_and_system_W,i.safety_reserve_W,i.storage_source_V,i.efficiency_floor,i.max_storage_A)):
        return 0.0
    if not (11.4<=i.storage_source_V<=12.6 and 0<i.efficiency_floor<=.90 and 0<i.max_storage_A<=5.5 and i.reserved_cpu_and_system_W>=0 and i.safety_reserve_W>=0):
        return 0.0
    return min(i.max_storage_A*i.storage_source_V,max(0.0,i.source_budget_W-i.reserved_cpu_and_system_W-i.safety_reserve_W)*i.efficiency_floor)

def admit_one(i,active_reserved_W,requested_worst_W,measured_active_W,previous_start_stable):
    if not previous_start_stable or not all(math.isfinite(v) and v>=0 for v in (active_reserved_W,requested_worst_W,measured_active_W)):
        return False
    return requested_worst_W>0 and max(active_reserved_W,measured_active_W)+requested_worst_W<=storage_budget(i)
