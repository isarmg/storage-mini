#!/usr/bin/python3
"""Non-release topology alternative: remove large-current PP1 bypass physically.
Do not install on operational machine; central A3 remains deliberately inhibited."""
import pathlib,json,pcbnew as p
R=pathlib.Path(__file__).resolve().parent
B=p.LoadBoard(str(R.parent/'panel/DOCK-PD-PANEL-A5.kicad_pcb'))
P=json.loads((R.parent/'panel/panel-parts.json').read_text())
F={f.GetReference():f for f in B.GetFootprints()};q=F['Q1'];B.Remove(q)
P=[a for a in P if a['ref']!='Q1']
u=F['U2']
for pad in u.Pads():
 if pad.GetNumber()=='17':pad.SetNetCode(0)
for a in P:
 if a['ref']=='U2':
  del a['pins']['17'];a['value']='TPD4S480 RUK0020B EPR protector; EPR_BLK_G physical NC';u.SetValue(a['value'])
# Remove the now-empty gate net, not the VBUS_LV sense connection.
for n in B.GetNetsByNetcode().values():
 if n.GetNetname()=='SPR_BYPASS_GATE':B.Remove(n);break
p.SaveBoard(str(R/'DOCK-PD-PANEL-A5-PP3.kicad_pcb'),B)
(R/'panel-parts.json').write_text(json.dumps(P,indent=2)+'\n')
