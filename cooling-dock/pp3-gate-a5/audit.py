#!/usr/bin/env python3
"""Factual endpoint inheritance + electrical corner screen; no release permission."""
import json,pathlib,itertools,math,pcbnew as p
R=pathlib.Path(__file__).resolve().parent;S=R.parent/'pp3-central-a4'
P={a['ref']:a for a in json.loads((R/'parts.json').read_text())};O={a['ref']:a for a in json.loads((S/'parts.json').read_text())}
A=p.LoadBoard(str(S/'DOCK-CENTRAL-PP3-A4.kicad_pcb'));B=p.LoadBoard(str(R/'DOCK-CENTRAL-PP3-GATE-A5.kicad_pcb'));fa={f.GetReference():f for f in A.GetFootprints()};fb={f.GetReference():f for f in B.GetFootprints()}
moves={}
def pads(f):return sorted((str(a.m_Uuid.AsString()),a.GetNumber(),a.GetNetname()) for a in f.Pads())
assert set(fa)<=set(fb) and set(O)<=set(P)
for ref in fa:
 a,b=fa[ref],fb[ref]
 assert a.m_Uuid.AsString()==b.m_Uuid.AsString() and pads(a)==pads(b) and a.GetOrientationDegrees()==b.GetOrientationDegrees() and str(a.GetFPID().GetLibNickname())==str(b.GetFPID().GetLibNickname()) and str(a.GetFPID().GetLibItemName())==str(b.GetFPID().GetLibItemName())
 assert O[ref]['pins']==P[ref]['pins']
 if a.GetPosition()!=b.GetPosition():moves[ref]={'old_mm':[O[ref]['gx'],O[ref]['gy']],'new_mm':[P[ref]['gx'],P[ref]['gy']]}
assert set(moves)=={'C104','R114','R113','C105'},moves
for net,refs in [('BOTH_GATES_LOW_PENDING',{'U312','U316','R393'}),('HGATE_ACTIVE_PENDING',{'U330','R394'})]:
 assert {r for r,a in P.items()if net in a['pins'].values()}==refs
for net,refs in [('HGATE_LOW_OBS',{'U507','R511','TP501'}),('DGATE_LOW_OBS',{'U507','R512','TP502'}),('HGATE_ACTIVE_OBS',{'U507','R513','TP503'})]:
 assert {r for r,a in P.items()if net in a['pins'].values()}==refs
assert P['JP301']==O['JP301'] and P['JP301']['dnp'] and P['U201']==O['U201']
assert P['U501']['pins']=={'1':'GATE_MON_BIAS_EN_FLT','2':'PD_HOLD_3V3','3':'GND','4':'GND','5':'GND','6':'GND','7':'GATE_MON_ISO5','8':'GATE_MON_ISO5','9':'GATE_COMMON_SOURCE','10':'GATE_COMMON_SOURCE','11':'GATE_COMMON_SOURCE','12':'GATE_COMMON_SOURCE'}
assert P['U507']['pins']['1']=='GATE_MON_ISO5' and P['U507']['pins']['2']=='GATE_COMMON_SOURCE' and P['U507']['pins']['7']=='GATE_COMMON_SOURCE' and P['U507']['pins']['10']=='GND'
# Resistor screen uses ±3% combined initial 1%, temperature 1%, aging screen 1%.
# Input manufacturer's full temperature typical-test bias spec is 1.5nA per input at nominal 12V,
# not a guaranteed system board value at 5V. Add modeled board leakage 10nA midpoint.
T=(.97,1.03);tmp=[]
for at,ab,rt,rb,v,sign in itertools.product(T,T,T,T,(4.8,5.2),(-1,1)):
 t=4.7e6*at;b=1e6*ab;k=b/(t+b);rth=t*b/(t+b)
 err=.0044+.005+(3e-9+10e-9)*rth+1.5e-9*1e4 # shared HGATE two inputs; independent leakage screen
 lo=v*1e4*rb/(1.8e6*rt+1e4*rb);hi=v*1e4*rb/(470e3*rt+1e4*rb)
 tmp.append(((lo+sign*err)/k,(hi+sign*err)/k))
# normal monitor input drain current bound screen at 15V gate/drain and ±3% resistor
nom=15/(4.7e6+1e6);bound=15/((4.7e6+1e6)*.97)+3e-9+100e-9
assert bound<39e-6*.1
# The modeled hold reservoir from prior study. Not a guarantee, no extra capacitance physically added.
E=.5*.006*.6*(10.5**2-5.2**2);discharge=.563
hold=[{'input_W':w,'hold_s':E/w,'ratio_to_48V_220uF_discharge':E/w/discharge,'cap_nominal_mF_for_10pct_time_margin':1000*2*w*discharge*1.1/(.6*(10.5**2-5.2**2))} for w in (.20,.25,.27,.30,.35)]
# F suffix can only guarantee low when the receiving supply is valid; these observed-only
# signals are not actual permission logic. With A4 JP301 open and pending nets low, no attach path.
d={'A4_unchanged_footprints_and_pad_UUIDs_net_mapping':len(fa),'new_footprints':len(fb)-len(fa),'original_positions_moved_only':moves,'old_JP301_open_DNP':True,'old_SPR5_5V_RAW_preserved':True,'diagnostic_observed_outputs_not_on_enable_network':True,'actual_all_DNP':all(f.GetAttributes()&p.FP_DNP for f in fb.values()),'gate_monitor_current_nominal_uA_15V':nom*1e6,'gate_monitor_current_screen_upper_uA_15V':bound*1e6,'HGATE_datasheet_min_uA':39,'load_fraction_of_min_pct':bound/39e-6*100,'gate_low_threshold_screen_V':[min(x[0]for x in tmp),max(x[0]for x in tmp)],'gate_active_threshold_screen_V':[min(x[1]for x in tmp),max(x[1]for x in tmp)],'board_midpoint_leakage_assumed_not_verified_nA':10,'additional_gate_to_source_leakage_assumed_not_verified_nA':100,'hold_reservoir_energy_J_assumed':E,'hold_sensitivity':hold,'release':False,'notes':'No proven hot FET off threshold, no single-fault proof, no dynamic gate load proof; top divider resistor open can falsely read low, and actual EMI/creepage/3.3V brownout unqualified. 5.7M divider is a modeled <10% load under explicit assumptions only. UCC33020 no-load max15mA on 3.3V, additional 0.07W held-input screen not guaranteed.'}
(R/'electrical-screen.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
