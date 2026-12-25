"""Host-only diagnostic arithmetic; no GPIO, motor, power, hardware or firmware actions."""
import json,pathlib,math
def rpm_from_pulses(edges,observation_ms,*,valid_input):
 if not valid_input or observation_ms<=0 or not isinstance(edges,int) or edges<0:return None
 if edges==0:return None  # missing pulse cannot distinguish stopped/disconnected until real endpoint available
 return edges*60000/(2*observation_ms)
def offline_result(samples):
 return dict(reference_rpm=[rpm_from_pulses(p,t,valid_input=v) for p,t,v in samples], actual_fan_feedback_valid=False,fan_pwm_emitted=False,compressor_enable=False,host_enable=False,hv_enable=False)
def main():
 assert rpm_from_pulses(493,1000,valid_input=True)==14790
 assert rpm_from_pulses(0,1000,valid_input=True) is None
 assert rpm_from_pulses(20,0,valid_input=True) is None
 assert rpm_from_pulses(-1,1000,valid_input=True) is None
 assert rpm_from_pulses(493,1000,valid_input=False) is None
 assert rpm_from_pulses(493.1,1000,valid_input=True) is None
 d=offline_result([(493,1000,True),(0,1000,True),(493,1000,False)])
 assert d['reference_rpm']==[14790,None,None] and not any(d[k] for k in d if k!='reference_rpm')
 count=0
 import itertools
 for s in itertools.product([(493,1000,True),(0,1000,True),(493,1000,False)],repeat=3):
  v=offline_result(s);assert not any(v[k]for k in v if k!='reference_rpm');count+=1
 rmin=10000*.95;rmax=10000*1.05
 report=dict(reference_fan='9GA0648P1K03 independent reference only',rated_rpm=14800,tach_typical_pulses_per_rev=2,rated_reference_tach_hz=14800*2/60,rated_reference_tach_period_ms=60000/(14800*2),
 pwm_reference_frequency_hz=25000,pwm_reference_period_us=40,tach_pullup_ohm=10000,tach_pullup_tolerance_assumed=.05,tach_pullup_max_mA=3600/rmin,tach_pullup_3ch_max_mA=3*3600/rmin,
 generic_tach_sink_max_mA=5,generic_tach_VOL_max_V=.6,stm32_assumed_min_VDD_V=2.7,stm32_standard_input_VIL_max_min_VDD_V=.3*2.7,conditional_low_noise_margin_V=.3*2.7-.6,
 example_line_C_pf=200,example_pullup_30_70_rise_us=math.log(7/3)*rmax*200/1e6,gate_pulldown_nom_ohm=100000,pwm_MCU_pads_physical_open=True,tach_MCU_pads_physical_open=True,
 no_fan_power_on_signal_connector=True,nominal_48V_motor_supply_three_reference_rated_W=3*11.52,synthetic_all_invalid_actuator_states=count,test=d)
 pathlib.Path(__file__).with_name('fan-diagnostic.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
