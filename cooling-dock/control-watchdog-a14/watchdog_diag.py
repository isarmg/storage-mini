"""Host-only diagnostic timing arithmetic. No generated WDI, no hardware operation."""
import json,pathlib,itertools
# TI TPS3430 Rev.A table6.6, CWD=NC, SET0=SET1=1, CRST=NC.
LOWER=(680,800,920);UPPER=(1360,1600,1840);RST=(170,200,230)
def timing(interval_ms):
 if interval_ms is None:return 'missing'
 if interval_ms<=LOWER[2]:return 'not_guaranteed_early'
 if interval_ms>=UPPER[0]:return 'not_guaranteed_late'
 return 'within_reference_guarded_window'
def diagnose(dt,vdd_present,wdo_low):
 # WDI disconnected, WDO isolated local DNP, output below VPOR undefined: not a safe permission.
 return dict(reference_interval_class=timing(dt),reference_voltage_claimed=vdd_present,reference_wdo_low_claimed=wdo_low,actual_watchdog_valid=False,hardware_wdi_emitted=False,compressor_enable=False,host_enable=False,hv_enable=False)
def main():
 assert timing(920)=='not_guaranteed_early'
 assert timing(1360)=='not_guaranteed_late'
 assert timing(1100)=='within_reference_guarded_window'
 assert timing(None)=='missing'
 n=0
 for case in itertools.product([None,0,679,680,800,920,921,1100,1359,1360,1600,1840],[False,True],[None,False,True]):
  d=diagnose(*case);assert not any(d[k]for k in ('actual_watchdog_valid','hardware_wdi_emitted','compressor_enable','host_enable','hv_enable'));n+=1
 report=dict(reference='TPS3430DRCR Rev.A table6.6 SET0=SET1=1 CWD and CRST NC, DNP',lower_ms_min_typ_max=LOWER,upper_ms_min_typ_max=UPPER,reset_ms_min_typ_max=RST,
 guarded_window_strict_ms=[920,1360],example_unimplemented_interval_ms=1100,reference_early_margin_ms=180,reference_late_margin_ms=260,
 vdd1_vdd2_joined_native=True,local_wdo_pullup_nominal_ohm=10000,existing_bypass_nominal_nF=100,wdi_hardware_connected=False,wdo_actuator_connected=False,
 VDD_operating_min_V=1.6,VDD_operating_max_V=6.5,WDO_undefined_below_VPOR=True,wd_reference_falling_edge_only=True,synthetic_all_outputs_false_cases=n)
 pathlib.Path(__file__).with_name('watchdog-diagnostic.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
