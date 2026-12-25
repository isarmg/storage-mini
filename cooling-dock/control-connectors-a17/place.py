#!/usr/bin/python3
"""Two unconnected receiver pull-downs moved; no connector or copper changes."""
import pcbnew as p,pathlib,json
R=pathlib.Path(__file__).resolve().parent;D=R.parent
B=p.LoadBoard(str(D/'control-connectors-a16/DOCK-CENTRAL-CONNECTORS-A16.kicad_pcb'));B.BuildConnectivity();C=B.GetConnectivity()
P=json.loads((D/'control-connectors-a16/parts.json').read_text());F={f.GetReference():f for f in B.GetFootprints()}
for ref,x,y,ang in [('R330',63.5,3.0,90),('R331',61.75,1.8,90)]:
 f=F[ref];assert all(len([i for i in C.GetConnectedItems(q)if isinstance(i,p.PAD)])==1 for q in f.Pads())
 f.SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y)));f.SetOrientationDegrees(ang)
 a=next(a for a in P if a['ref']==ref);a.update(x=x,y=y,gx=x+35,gy=y+80,angle=ang)
(R/'parts.json').write_text(json.dumps(P,indent=2)+'\n')
p.SaveBoard(str(R/'DOCK-CENTRAL-CONNECTORS-A17.kicad_pcb'),B)
(R/'DOCK-CENTRAL-CONNECTORS-A17.kicad_pro').write_bytes((D/'control-connectors-a16/DOCK-CENTRAL-CONNECTORS-A16.kicad_pro').read_bytes())
