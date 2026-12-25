#!/usr/bin/python3
"""Only reposition the unrouted U507 secondary-side bypass C513; locked J107 and all old copper unchanged."""
import pcbnew as p,pathlib,json
R=pathlib.Path(__file__).resolve().parent;D=R.parent
B=p.LoadBoard(str(D/'control-connectors-a15/DOCK-CENTRAL-CONNECTORS-A15.kicad_pcb'))
f=next(f for f in B.GetFootprints()if f.GetReference()=='C513')
B.BuildConnectivity();C=B.GetConnectivity()
assert all(len([i for i in C.GetConnectedItems(q) if isinstance(i,p.PAD)])==1 for q in f.Pads())
f.SetPosition(p.VECTOR2I(p.FromMM(18.05),p.FromMM(2.4)));f.SetOrientationDegrees(270)
P=json.loads((D/'control-connectors-a15/parts.json').read_text());a=next(a for a in P if a['ref']=='C513')
a.update(x=18.05,y=2.4,gx=53.05,gy=82.4,angle=-90)
(R/'parts.json').write_text(json.dumps(P,indent=2)+'\n')
p.SaveBoard(str(R/'DOCK-CENTRAL-CONNECTORS-A16.kicad_pcb'),B)
(R/'DOCK-CENTRAL-CONNECTORS-A16.kicad_pro').write_bytes((D/'control-connectors-a15/DOCK-CENTRAL-CONNECTORS-A15.kicad_pro').read_bytes())
