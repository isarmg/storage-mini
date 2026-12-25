"""Read actual layout declarations, screen conditional discharge; never release hardware."""
import json, math, re
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def parts(path):
    return {p['ref']:p for p in json.loads((ROOT/path).read_text())}
a=parts('pp3-gate-a5/parts.json')
b=parts('pd-power-a2/parts.json')
p=parts('spr-isolation-a4/panel-single-source/panel-parts.json')
def cap(part):
    m=re.search(r'(\d+(?:\.\d+)?)\s*(uF|nF|pF)',part['value'])
    assert m,part
    return float(m[1])*{'uF':1,'nF':.001,'pF':.000001}[m[2]]
def pins(part, **kw):
    assert all(part['pins'][k]==v for k,v in kw.items()),part
def caps(parts, net):
    return {r:cap(v) for r,v in parts.items() if r.startswith('C') and net in v['pins'].values()}
raw=caps(b,'PPHV_ISOLATED'); assert raw=={'C1':100,'C5':56,'C9':4.7,'C10':4.7,'C25':1,'C26':.1,'C32':1}
assert 'DNP policy' in b['C1']['value']
converter=sum(v for r,v in raw.items() if r!='C1'); assert abs(converter-67.5)<1e-8
port=caps(p,'PORT_VBUS_ISOLATED'); assert port=={'C15':.1,'C8':.01}
assert caps(a,'GATE_PORT_VBUS_ISOLATED')=={}
assert caps(p,'VBUS_DIVIDED')=={'C7':.1}
pins(a['Q301'],**{'1':'GATE_COMMON_SOURCE','2':'GATE_COMMON_SOURCE','3':'GATE_COMMON_SOURCE','4':'GATE_GATE_Q1','5':'GATE_CONVERTER_VBUS_ISOLATED'})
pins(a['Q302'],**{'1':'GATE_COMMON_SOURCE','2':'GATE_COMMON_SOURCE','3':'GATE_COMMON_SOURCE','4':'GATE_GATE_Q2','5':'GATE_PORT_VBUS_ISOLATED'})
pins(a['JP301'],**{'1':'PP3_PANEL_PROOF_PENDING','2':'PP3_COMMISSION_RELEASE'})
assert 'OPEN DNP' in a['JP301']['value']
for i in range(4):
    r=a[f'R{301+i}']; assert '150R 2W' in r['value']
    pins(r,**{'1': 'GATE_PORT_VBUS_ISOLATED' if i==0 else f'GATE_DSEG{i}','2':'GATE_DISCH_DRAIN' if i==3 else f'GATE_DSEG{i+1}'})
pins(a['Q306'],**{'1':'GATE_DISCH_GATE','2':'GND','3':'GATE_DISCH_DRAIN'})
pins(a['Q305'],**{'1':'ACTIVE_PATH','2':'GND','3':'GATE_DISCH_GATE'})
pins(a['R319'],**{'1':'HOLD_12V','2':'GATE_DISCH_GATE'})
pins(a['R320'],**{'1':'GATE_DISCH_GATE','2':'GND'})
pins(a['R393'],**{'1':'BOTH_GATES_LOW_PENDING','2':'GND'})
pins(a['R337'],**{'1':'ACTIVE_PATH','2':'GND'})
assert all(s in v['value'] for v,s in [(a['R319'],'10k'),(a['R320'],'100k'),(a['C305'],'100nF'),(a['R312'],'10k')])
pins(p['U2'],**{'10':'PD_LDO_3V3','16':'EPR_EN','19':'VBUS_DIVIDED','20':'PORT_VBUS_ISOLATED'})
pins(p['U1'],**{'6':'FAULT_N','18':'EPR_EN','31':'PD_SOURCE_ROLE_VALID_PENDING'})
pins(p['TP8'],**{'1':'PD_SOURCE_ROLE_VALID_PENDING'})
hold=json.loads((ROOT/'hold-a6/hold-budget.json').read_text())
assert hold['nominal_bank_uF']==8400
hs={x['held_load_input_W']:x['hold_s'] for x in hold['hold_screens'] if x['effective_fraction']==.56 and x['held_load_input_W'] in (.27,.35) and x['reservoir_leak_A']==.0022 and x['port_uF']==220 and x['discharge_resistor_ohm']==600}
assert len(hs)==2
def rc(c,v,target):return 616*c*1e-6*math.log(v/target)
cases=[]
for c,meaning in [(100.11,'sink limit + nominal local port cap; excludes parasitics'),(110,'conditional measured total target incl sink and local parasitics'),(120,'sensitivity'),(167.61,'converter nominal bulk remains connected'),(177.5,'110uF target plus converter nominal bulk'),(220,'legacy sensitivity'),(267.61,'converter bulk plus optional 100uF remains connected'),(330,'legacy high sensitivity')]:
    for v in (48,51):
        t5,t0,t24=(rc(c,v,t) for t in (5.5,.8,24))
        cases.append(dict(total_uF=c,meaning=meaning,start_V=v,ideal_RC_t5_s=t5,ideal_RC_t0_s=t0,ideal_RC_t24_s=t24,transition_delay_margin_s=min(.275-t5,.650-t0),hold_ratio_no_delay={str(w):h/t0 for w,h in hs.items()},max_total_delay_with_10pct_reserve_s={str(w):min(.275-t5,.650-t0,h/1.1-t0) for w,h in hs.items()},resistor_energy_each_J=.5*c*1e-6*(v*v-.8*.8)/4))
screen=dict(status='CONDITIONAL NO_RELEASE NO_HARDWARE_TEST',source_caps_nominal_uF=raw,converter_intent_nominal_uF=converter,port_caps_nominal_uF=port,central_direct_caps_uF={},sense_only_cap_uF=.1,source_bulk_dedicated_min_uF=10,source_bulk_shared_min_uF=120,sink_direct_negotiated_max_uF=100,limits_from_transition_start_s={'safe5':.275,'safe0':.650},hold_s=hs,resistance_ohm_assumed=616,gate_RC_tau_s=(10000*100000/110000)*100e-9,gate_final_at_hold_5p2_V=5.2*100/110,gate_4p5_rise_at_hold_5p2_s=-(10000*100000/110000)*100e-9*math.log(1-4.5/(5.2*100/110)),cases=cases,not_proven=['isolated 110uF total max over bias/tolerance/temperature','physical Q301/Q302 turnoff and no remaining energy feed','held rail sequencing including TPD VPWR','BSS123 on resistance at actual gate and temperature','discharge SOA and repeated pulses','source GPIO mapping and negative transition behavior','real waveform timing and firmware','single fault safety'])
print(json.dumps(screen,indent=2,sort_keys=True))
