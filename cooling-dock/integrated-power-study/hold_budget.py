#!/usr/bin/env python3
"""Conditional energy/RC budget, no measured load or USB timing claim."""
import math,json,pathlib
Rworst=600*1.01+10
# TPS3700 independent falling threshold including 0.1% divider and +/-25nA INA bias.
vfall_min=.387*(1+263e3*.999/(10e3*1.001))-25e-9*263e3*1.001
vrise_max=.404*(1+263e3*1.001/(10e3*.999))+25e-9*263e3*1.001
cases=[]
for capfactor in (.5,.6,.8):
 for p in (.1,.2,.3):
  for c in (47,100,220,330):
   hold=.5*.006*capfactor*(10.5**2-5.2**2)/p
   discharge=Rworst*c*1e-6*math.log(51/.8)
   cases.append(dict(cap_fraction=capfactor,held_input_W=p,vbus_uF=c,hold_s=hold,discharge_s=discharge,margin_ratio=hold/discharge,with_10percent_timing_margin_pass=hold>=1.1*discharge))
case=next(a for a in cases if a['cap_fraction']==.6 and a['held_input_W']==.2 and a['vbus_uF']==220)
d=dict(nominal_hold_uF=6000,capacitance_tolerance_pct=20,initial_charge_A=12/33,initial_resistor_W=12**2/33,charge_R_energy_J=.5*.006*12**2,nominal_5tau_charge_s=5*33*.006,discharge_R_nominal_ohm=600,discharge_R_model_ohm=Rworst,initial_R_each_W=51**2/(600**2)*150,initial_current_A=51/600,energy_each_220uF_J=.5*220e-6*51**2/4,hold_ready_falling_min_V=vfall_min,hold_ready_rising_max_V=vrise_max,design_assumption_case=case,cases=cases,limits=['Hold cap effective 60% nominal is sensitivity, not device guaranteed after ESR/temp/aging.', 'Total load 0.2W including loss, gate and PD controller is an assumption. Need actual load and VBUS capacitance measurement.', 'R each 2W specified only with vendor thermal pad area. 1.084W pulse initial, 0.0715J each for 220uF; verify pad heat, repetition, BSS123 gate/SOA and absence of external source.', 'Charge 33R initially 4.36W, 0.432J nominal, verify pulse chart and 1A converter current including concurrent loads.', 'HOLD_READY must gate actual hardware and both rails; comparator 450us start-up valid and brownout sequence test required.', 'Use 10.5V starting model below calculated min hold threshold; 5.2V ending model supports BSS123 gate only under established conducting conditions.', 'Model does not establish USB-PD standard timing or actual fault tolerance.'])
pathlib.Path(__file__).with_name('hold-budget.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps({x:d[x] for x in ['hold_ready_falling_min_V','hold_ready_rising_max_V','design_assumption_case']},indent=2));assert vfall_min>10.5 and case['with_10percent_timing_margin_pass']
