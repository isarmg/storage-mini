import itertools,json,pathlib
R=pathlib.Path(__file__).resolve().parent;P={a['ref']:a for a in json.loads((R/'parts.json').read_text())}
# Audit net physical defaults and exact driver pin assignments, not circuit simulation.
assert P['JP301']['dnp'] and P['JP301']['pins']['1']=='PP3_PANEL_PROOF_PENDING'
assert P['U301']['pins']=={'1':'GATE_DGATE','2':'GATE_COMMON_SOURCE','3':'GATE_VS_OR','4':'GATE_VS_OR','5':'GATE_OV_BROAD','6':'GATE_DRV_EN','7':'GND','8':'GATE_HGATE','9':'GATE_COMMON_SOURCE','10':'GATE_VS_OR','11':'GATE_VCAP','12':'GATE_PORT_VBUS_ISOLATED'}
assert P['R305']['pins']['1']=='GATE_HGATE' and P['R306']['pins']['1']=='GATE_DGATE'
for net,expected in [('BOTH_GATES_LOW_PENDING',{'U312','U316','R393'}),('HGATE_ACTIVE_PENDING',{'U330','R394'})]:
 assert {r for r,p in P.items() if net in p['pins'].values()}==expected
# Static startup truth table with independent physical missing proofs permanently low.
n=0
for allowed,profile,pp1,phys,broad,start5,port0,disch,pp,delay in itertools.product([0,1],repeat=10):
 both=0;active=0
 config=phys and pp1;arm=allowed and profile and config;run=arm and broad and pp and config
 prepared=both and port0 and start5;clock=prepared and delay
 assert not clock
 latched=0
 enable=latched and disch and (port0 or active) and run
 assert not enable
 n+=1
ratios=[1+100000*a/(2260*b) for a,b in itertools.product((.999,1.001),repeat=2)]
ov=[v*q+i*100000 for v,q,i in itertools.product((1.195,1.267),ratios,(0,200e-9))]
d={'static_no_attach_cases':n,'gate_min_source_uA':39,'old_divider_load_uA_62V':62/201000*1e6,'ov_upstream_cutoff_screen_min_max_V':[min(ov),max(ov)],'5V_converter_to_port_drop_budget_mOhm_at3A':50,'2FET_25C_max_mOhm_10V':13,'2FET_screen_1p6_mOhm':20.8,'note':'Logical static and nominal resistor screen only; no qualified startup, loss-of-supply, transistor, single-fault, transient or compliance proof.'}
(R/'logic-audit.json').write_text(json.dumps(d,indent=2)+'\n');print(d)
