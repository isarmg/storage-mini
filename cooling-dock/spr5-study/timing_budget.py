#!/usr/bin/env python3
"""Sensitivity only; no measured PD load, or USB-IF compliance claim."""
import math,json,pathlib
R=1020*1.01+10
c_eff_nom=940e-6*.8
hold=[]
for capfactor in (.6,.8):
 for v in (10.5,11.0,11.5):
  for p in (.03,.06,.1,.2):
   e=.5*940e-6*capfactor*(v*v-5.2**2)
   hold.append(dict(cap_fraction=capfactor,vstart_V=v,total_cap_input_power_W=p,energy_J=e,hold_s=e/p,max_discharge_cap_uF=(e/p)/(R*math.log(51/.8))*1e6))
discharge=[dict(C_uF=c,t_to_24V_s=R*c*1e-6*math.log(51/24),t_to_0p8V_s=R*c*1e-6*math.log(51/.8))for c in [10,22,47,100,220]]
out=dict(discharge_resistor_nom_ohm=1020,worst_model_ohm=R,initial_each_resistor_W=51**2/(1020**2)*255,initial_charge_A=12/33,initial_charge_R_W=12**2/33,hold_gate_min_V=5.2,hold=hold,discharge=discharge,notes=['Cap fraction 0.6 sensitivity vs initial capacitor tolerance -20%; ESR, aging and temperature not known; use actual measured rail load.', 'Effective power includes converter loss, comparators, PD IC and gate drive; not 3.3V output power.', '10 ohm MOSFET high model conditional on >4.5V gate; below 5.2V reservoir the model no longer applies.', 'No external source connected. 51V to 0.8V is resistor-capacitor model only, no certified protocol timing or switch SOA.', 'Actual capacitor bank charge resistor pulse and brownout order, command and mutual exclusion unresolved.'])
pathlib.Path(__file__).with_name('timing-budget.json').write_text(json.dumps(out,indent=2)+'\n')
assert discharge[3]['t_to_0p8V_s']>next(a['hold_s'] for a in hold if a['cap_fraction']==.8 and a['vstart_V']==10.5 and a['total_cap_input_power_W']==.1)
print(json.dumps({'discharge':discharge,'worst100uF_hold_pass':False},indent=2))
