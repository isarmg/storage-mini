#!/usr/bin/python3
"""Verify actual native schematics via physical pad assignments and unchanged geometry.
The PP3 alternative is not full source isolation: TPD 20mA sense remains.
"""
import pathlib,pcbnew as p,json
R=pathlib.Path(__file__).resolve().parent
def board(path):return p.LoadBoard(str(path))
a=board(R/'panel/DOCK-PD-PANEL-A5.kicad_pcb');b=board(R/'panel-single-source/DOCK-PD-PANEL-A5-PP3.kicad_pcb');c=board(R.parent/'interlock-a3/central/DOCK-CENTRAL-A3.kicad_pcb')
def parts(b):return {f.GetReference():f for f in b.GetFootprints()}
A,B,C=map(parts,(a,b,c))
def pads(f):return {x.GetNumber():x.GetNetname()for x in f.Pads()if x.GetNumber()}
assert set(A)-set(B)=={'Q1'} and set(B)-set(A)==set()
changes={}
for n,f in B.items():
 old=A[n];assert f.GetPosition()==old.GetPosition() and f.GetOrientationDegrees()==old.GetOrientationDegrees() and f.IsFlipped()==old.IsFlipped()
 x,y=pads(old),pads(f)
 if x!=y:changes[n]={k:[v,y[k]]for k,v in x.items()if v!=y[k]}
assert changes=={'U2':{'17':['SPR_BYPASS_GATE','']}},changes
assert pads(B['U2'])['19']=='VBUS_DIVIDED' and pads(B['U2'])['20']=='PORT_VBUS_ISOLATED'
assert pads(B['U1'])['26']==pads(B['U1'])['27']=='VBUS_DIVIDED'
assert pads(B['U1'])['28']==pads(B['U1'])['29']=='PP5V_PENDING'
assert pads(C['JP301'])=={'1':'SPR_PATH_OFF_FEEDBACK_PENDING','2':'SPR_VBUS_OFF_VERIFIED_PENDING'}
assert C['JP301'].GetAttributes()&p.FP_DNP and C['JP301'].GetValue().startswith('OPEN DNP')
assert not len(a.GetTracks()) and not len(b.GetTracks()) and not len(c.GetTracks())
assert not len(a.Zones()) and not len(b.Zones()) and not len(c.Zones())
u=B['U3'];dims=[(p.ToMM(x.GetSize().x),p.ToMM(x.GetSize().y))for x in u.Pads()]
assert all(sorted(z)==[.42,1.15]for z in dims),dims
d={'removed_from_alternative_only':'Q1','changed_physical_pin_assignments':changes,'all_surviving_panel_origins_angles_side_preserved':True,'original_A3_JP301':'OPEN DNP, not jumpered','native_PP5V_preserved':True,'remaining_TPD_sense_path':'VBUS_LV max20mA; cannot carry the 5V rated current','EEPROM_native_pads_mm':dims,'EEPROM_min_adjacent_pad_nominal_gap_mm':.65-.42,'route_counts':[len(x.GetTracks())for x in (a,b,c)],'release_state':'NOT RELEASED; PP3-only native panel alternative, central A3 remains inhibited; current A5 retains original Q1 and topology'}
(R/'topology-verification.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
