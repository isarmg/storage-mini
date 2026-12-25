"""Safety-first source-budget study. Not device firmware, no hardware I/O.
No output contract is advertised until the actual power supply and PD path qualify.
"""
from dataclasses import dataclass
from math import isfinite
@dataclass(frozen=True)
class Config:
    proven_psu_w: float|None=None
    proven_eta_floor: float|None=None
    proven_aux_and_fan_w: float|None=None
    margin_w: float|None=None
    proven_compressor_peak_w: float|None=None
    source_path_qualified: bool=False
    compressor_driver_qualified: bool=False
def decide(c:Config, active_pd_w, compressor_requested=False):
    fields=(c.proven_psu_w,c.proven_eta_floor,c.proven_aux_and_fan_w,c.margin_w,c.proven_compressor_peak_w)
    if any(type(v) not in (int,float) or not isfinite(v) or v<=0 for v in fields) or not (0<c.proven_eta_floor<=1) or c.source_path_qualified is not True:
        return {'allowed_pd_ceiling_w':0,'authorize_compressor':False,'reason':'unqualified power path or budget'}
    if type(active_pd_w) not in (int,float) or not isfinite(active_pd_w) or active_pd_w<0 or active_pd_w>240:
        return {'allowed_pd_ceiling_w':0,'authorize_compressor':False,'reason':'invalid negotiated contract'}
    rem=c.proven_psu_w-c.proven_aux_and_fan_w-c.margin_w
    pd_only=min(240,max(0,rem*c.proven_eta_floor))
    with_peak=min(240,max(0,(rem-c.proven_compressor_peak_w)*c.proven_eta_floor))
    go=compressor_requested is True and c.compressor_driver_qualified is True and rem>=c.proven_compressor_peak_w and active_pd_w<=with_peak
    # Do not grant the compressor if the active PD contract exceeds concurrent capacity.
    # No logic here revokes or mutates an existing USB-PD contract.
    return {'allowed_pd_ceiling_w':with_peak if go else pd_only,'authorize_compressor':go,'concurrent_peak_pd_ceiling_w':with_peak,'reason':'nominal verified-input arithmetic only'}
if __name__=='__main__':
 import json
 out={'unqualified_current_dock':decide(Config(),0,True),'hypothetical_600w':decide(Config(600,.9,35,20,360,True,True),140,True),'hypothetical_600w_with_240w_existing_contract':decide(Config(600,.9,35,20,360,True,True),240,True),'hypothetical_400w':decide(Config(400,.9,35,20,360,True,True),0,True)}
 print(json.dumps(out,indent=2))
