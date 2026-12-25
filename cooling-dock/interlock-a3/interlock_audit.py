#!/usr/bin/env python3
"""Explicit hardware logic/table audit and tolerance screening; no circuit or firmware release."""
import itertools,math,json,pathlib
R=pathlib.Path(__file__).resolve().parent
# Same exact assigned nets as new PCB. Release jumper is open by default.
names=['host','wd','ctrl_power','fault_ok','pd_role','hold','port_overvoltage_ok','pp5v_ready','hv_request','pp_en_buffered','bq_ready','port_lt5v','hv_gate_low','hv_delay','spr_physical_feedback','release_closed','spr_delay','pp1_readback']
cnt=0;allowed=0;hv_cnt=0;default_hv=0;fault_hv=0;both=0;bad=[]
for bits in itertools.product((False,True),repeat=len(names)):
 a=dict(zip(names,bits));src_pre=a['host']and a['wd']and a['ctrl_power']
 pp5=src_pre and a['hold']and a['fault_ok']
 src=src_pre and a['fault_ok']and a['pd_role']and a['hold']and a['port_overvoltage_ok']and a['pp5v_ready']
 hv_off_live=a['hv_gate_low']and a['port_lt5v']and a['hv_delay']
 spr=src and (not a['hv_request'])and hv_off_live
 spr_raw=(not spr)and a['spr_physical_feedback']and a['release_closed']
 spr_off_live=spr_raw and a['spr_delay']
 reverse_arm=src and a['hv_request'] and spr_off_live and a['pp1_readback']
 hv=reverse_arm and a['bq_ready']and a['pp_en_buffered']
 active=spr or hv
 if spr and hv:both+=1
 if not a['release_closed'] and hv:default_hv+=1
 if not a['fault_ok'] and(hv or spr or pp5):fault_hv+=1
 assert not (spr and hv) and (not hv or a['release_closed']and a['spr_physical_feedback']and a['pp1_readback'])
 if not a['fault_ok']:assert not hv and not spr and not pp5
 if a['hv_request'] and a['hold']and src_pre and a['fault_ok']:assert pp5 # independent VCONN power
 cnt+=1;allowed+=int(spr);hv_cnt+=int(hv)
def comparator(top,bottom,ib):
 vals={}
 for name,vrange,nom in [('rising',(.396,.404),.400),('falling',(.387,.400),.3945)]:
  v=[x*(1+t/b)+i*t for x,t,b,i in itertools.product(vrange,[top*.999,top*1.001],[bottom*.999,bottom*1.001],[-ib,ib])]
  vals[name]={'nominal_V':nom*(1+top/bottom),'min_V':min(v),'max_V':max(v)}
 return vals
monitors={'BQ_UV':comparator(169000,10000,25e-9),'BQ_OV':comparator(1231000,10000,15e-9),'PORT_LT5V':comparator(124000,10000,15e-9),'PP5V_UV_SCREEN':comparator(110000,10000,25e-9),'PP5V_OV_SCREEN':comparator(124000,10000,15e-9)}
# Differential gate sensing threshold from divider equations, full ±5.5mV offset and ±20nA input bias.
# Include initial resistor tolerance plus illustrative 10ppm/K each over 100K; supplier TCR/lot confirmation required.
gate={}
for vs in [0,24,48,60]:
 out=[]
 for rtg,rbg,rts,rbs,rss,roff,vref,vos,ig,iss in itertools.product(*[[x*(1-.002),x*(1+.002)]for x in [191000,10000,191000,10000,51.1,1910000]], [3.0,3.6],[-.0055,.0055],[-20e-9,20e-9],[-20e-9,20e-9]):
  plus=(vs/rts+vref/roff-iss)/(1/rts+1/(rbs+rss)+1/roff)
  # gate divided input equation, solve raw gate voltage when comparator crosses
  vg=(plus+vos)*(1+rtg/rbg)+ig*rtg
  out.append(vg-vs)
 gate[str(vs)]={'gate_minus_source_threshold_min_V':min(out),'gate_minus_source_threshold_max_V':max(out)}
# RC is nominal design, effective capacitor lower bound must be characterized; continuous live AND removes stale delayed high.
# 100k,100nF currently in actual board. LVC1G17 table 3.0V VT+ range 1.48..1.92, exact leakage ±5uA.
rc=[]
for rr,cc,vdd,vt,il in itertools.product([99e3,101e3],[70e-9,110e-9],[3.0],[1.48,1.92],[-5e-6,5e-6]):
 final=vdd-.1-il*rr
 if final>vt:rc.append(-rr*cc*math.log(1-vt/final)*1e3)
d={'truth_table_cases':cnt,'both_enable_cases':both,'HV_enabled_with_actual_release_open_cases':default_hv,'fault_while_power_command_cases':fault_hv,'spr_command_cases':allowed,'hv_command_cases_only_hypothetically_released':hv_cnt,'hardware_release_state':'OPEN; independent physical SPR feedback absent; HV prohibited','monitors':monitors,'gate_common_source_voltage_sweep':gate,'gate_assumptions':'TLV1701 held12V, input common-mode divided to ~3V at source60V. Initial 0.1% + assumed 10ppm/K over100K, ±5.5mV full-temperature offset and ±20nA bias. Common gate monitor before separate gate resistors; not independent per MOSFET or a certified off guarantee.','RC_charge_ms_at_3V_screen':[min(rc),max(rc)],'RC_assumptions':'100k±1%, effective C assumed70–110nF, 3.0V logic limits from vendor, ±5uA input. Higher VDD and exact effective capacitor, temperature, leakage, propagation, diode reset and transients still to measure.','capacitance':{'local_part':'KEMET T520V227M010ATE025','nominal_uF':220,'initial_min_uF':176,'after_additional_20pct_life_uF':140.8,'remaining_temperature_bias_fraction_to_120':120/140.8,'full_additional_20pct_temperature_uF':112.64,'nominal_PP5V_remote_bulk_uF':220,'TDK_local_MLCC_each_nominal_uF':22,'assumed_typical_5p5V_residual_fraction':.35,'MLCC_each_screened_uF':22*.35*.8*.85*.9,'combined_local_full_screen_uF':112.64+2*22*.35*.8*.85*.9,'remote_bulk_not_counted_as_local':True,'note':'Local use only if panel actual gate passes. Temperature/lifetime combined independent worst case not proven; local 2×22uF 35V TDK MLCC bias curve typical; combined screen assumes 35% retained at 5.5V, ±20%, X5R −15%, 10% aging. Need measured biased effective capacitance or vendor evidence. Never claim 120uF full-life guarantee from typical bias plot.'},'not_qualified':['No actual PD configuration image, independent SPR VBUS off signal or wiring; open release jumper intentionally blocks HV.','PP1 0x26[8:6]=0 readback software only; require APP mode and freshness/watchdog.','Discharge resistance pulse/continuous and eFuse current-limit/inrush/SOA with new local + remote bulk; cable VCONN remains powered during normal HV request.','No injection or manufacturing; physical and software interlock verification separate.']}
cap_total=(264+220+10)*1.2e-6
slew=2.225e-6*26/(22e-9*.9)
d['efuse_inrush_screen']={'total_nominal_uF_assumed':494,'total_max_uF_assumed':cap_total*1e6,'slew_max_V_per_s':slew,'cap_charging_max_A':cap_total*slew,'with_315mA_VCONN_A':cap_total*slew+.315,'assuming_existing_3p52A_limit_min_using_7pct_A':3.52*.93,'3A_plus_315mA_A':3+.315,'3A_plus_VCONN_guaranteed':False,'stored_energy_at_5p5V_J':.5*cap_total*5.5**2,'note':'Assumes 22nF dVdT cap -10%, total bulk +20%, 5.5V endpoint. No actual cable/panel supply droop, switch SOA, repetitive charging, or current-limit verification.'}
(R/'interlock-audit.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
