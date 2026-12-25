#!/usr/bin/env python3
"""Explicitly non-measured loss of input screen; independent reservoir charge/load path."""
import math,json,pathlib
R=pathlib.Path(__file__).resolve().parent
# From installed auxiliary LM5164 divider 453k 1%, 49.9k 0.1%, reference 1.181..1.218.
auxV=[1.181*(1+453e3*.99/(49.9e3*1.001)),1.218*(1+453e3*1.01/(49.9e3*.999))]
# R612/613 inherited 263k/10k, each 0.1%, TPS3700 max source/sink INA bias 25 nA.
ready=[.387*(1+263e3*.999/(10e3*1.001))-25e-9*263e3*1.001,.404*(1+263e3*1.001/(10e3*.999))+25e-9*263e3*1.001]
# Explicit temperature/ESR/lead scenarios. 0.65V diode is screening assumption, not full-temp spec.
# Charge-current room-temp leakage ≤7×300uA at 25V after 2min, plus 263k + 10k divider.
# Charge equilibrium: source minus diode minus resistor×total leakage.
Cnom=.0084;Rcharge=33;Rchgmax=Rcharge*1.01
ready_screens=[];chargeVmargin=[]
for ve in [auxV[0],12.0,12.1,auxV[1]]:
 for vf in [.45,.55,.65]:
  for leak in [.0022,.005,.010]:
   eq=ve-vf-.1-Rchgmax*leak
   t=-Rchgmax*Cnom*1.2*math.log(1-ready[1]/eq) if eq>ready[1] else None
   ready_screens.append({'aux_source_V':ve,'charge_diode_drop_V_assumed':vf,'additional_rail_ripple_and_wiring_V':.1,'total_reservoir_leak_A_assumed':leak,'equilibrium_V':eq,'time_to_max_rising_threshold_s':t,'margin_V':eq-ready[1]})
# A5 screen previously 0.27W held input; includes power conversion and reserved source controller/diag,
# but not verified current. TI active source controller VIN3V3 typ3mA, no guaranteed max. Use 0.22–0.50W cases.
# Reserve drain model: constant load at downstream HOLD_12V, additional diode + series path loss,
# capacitor leakage included as separate constant current (2/5/10mA). Numerical integration across actual voltage.
def discharge_hold(C,p,ileak,vf,rs,vstart=10.5,vend=5.2):
 # Solve P=I×(Vcap - Vf - I*R); stop at downstream voltage limit, not reservoir voltage.
 iend=p/vend;stop=vend+vf+iend*rs
 if stop>=vstart:return 0
 n=2000;dv=(vstart-stop)/n;t=0
 for i in range(n):
  v=stop+(i+.5)*dv;d=v-vf
  a=d*d-4*rs*p
  if a<=0:return 0
  il=2*p/(d+math.sqrt(a))
  t+=C*dv/(il+ileak)
 return t
res=[]
for cf in [.5,.56,.6,.8]:
 for load in [.22,.27,.30,.35,.50]:
  for leak in [.0022,.005,.010]:
   for cport in [220,330]:
    h=discharge_hold(Cnom*cf,load,leak,.65,.25)
    for rohm in [600,480]:
     # 1% tolerance, +10Ω unqualified FET and harness; both options use same conservative model.
     t=(rohm*1.01+10)*cport*1e-6*math.log(51/.8)
     res.append({'effective_fraction':cf,'held_load_input_W':load,'reservoir_leak_A':leak,'port_uF':cport,'discharge_resistor_ohm':rohm,'hold_s':h,'discharge_s':t,'ratio':h/t,'ten_pct_margin_pass':h>=1.1*t})
pmax=auxV[1]**2/(33*.99);e=.5*Cnom*1.2*auxV[1]**2
# Resistance path screen only: peak midpoint MOS dissipation with external R and no external source.
stress=[]
for r in [600,480]:
 for c in [220,330]:
  rmin=r*.99;v=51;imax=v/rmin
  stress.append({'Rnom_ohm':r,'cport_uF':c,'Vbus_V':v,'initial_max_A_excluding_FET':imax,'each_resistor_power_upper_W':imax**2*(r/4)*1.01,'each_resistor_energy_equal_share_J':.5*c*1e-6*v*v/4,'mos_max_instantaneous_midpoint_W':v*v/(4*rmin),'mos_at_assumed_hot_1ohm_full_on_W':imax**2,'mos_100us_midpoint_energy_J':v*v/(4*rmin)*100e-6,'external_source_or_stuck_on_fault_not_covered':True})
d={'nominal_bank_uF':8400,'initial_min_uF':6720,'room_temp_post_endurance_min_derived_uF':4704,'bank_initial_max_uF':10080,'full_temperature_min_not_guaranteed':True,'aux_regulation_dc_screen_V':auxV,'ready_falling_min_and_rising_max_V':ready,'bank_leakage_20C_rated_voltage_after_2min_max_A':.0021,'charge_initial_current_conservative_A':auxV[1]/(33*.99),'charge_peak_resistor_W':pmax,'charge_R_energy_J_max_ideal':e,'nominal_5RC_s':5*Rcharge*Cnom,'charge_screens':ready_screens,'hold_screens':res,'discharge_stress_screens':stress,'release':False,'limitations':['No actual measured worst case held rail power, effective cold capacitance, hot leakage, EPR port capacitance, PP5V state, full discharge timing or gate monitor qualification.','4×120Ω remains separate sensitivity unless independently checked; worst-case SOA and resistor copper/thermal not established.','Physical JP301 remains open. No energization. Healthy-diode OR is not single-fault protection; diode short/open, capacitor short/open, rail brownout and independent discharge safety unvalidated.']}
(R/'hold-budget.json').write_text(json.dumps(d,indent=2)+'\n')
print('AUX V',auxV,'ready',ready,'charge max W/J',pmax,e)
for a in res:
 if a['effective_fraction']==.56 and a['held_load_input_W'] in (.27,.35) and a['reservoir_leak_A']==.0022: print(a)
