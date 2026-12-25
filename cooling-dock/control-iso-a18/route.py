#!/usr/bin/python3
"""Physical held-side local ISO7041 supply bypass/refresh ties; no other routes, no external rail or permit."""
import pcbnew as p,pathlib,json,uuid
R=pathlib.Path(__file__).resolve().parent;D=R.parent
B=p.LoadBoard(str(D/'control-connectors-a17/DOCK-CENTRAL-CONNECTORS-A17.kicad_pcb'))
F={f.GetReference():f for f in B.GetFootprints()};N={n.GetNetname():n for n in B.GetNetsByNetcode().values()}
def pos(r,k,n):
 q=next(q for q in F[r].Pads()if q.GetNumber()==k);assert q.GetNetname()==n
 return tuple(p.ToMM(v)for v in q.GetPosition())
def v(q):return p.VECTOR2I(*[p.FromMM(t)for t in q])
plan=[
 ('PD_HOLD_3V3',[pos('U507','16','PD_HOLD_3V3'),(17.9525,1.5275),pos('C513','1','PD_HOLD_3V3')]),
 ('GND',[pos('U507','15','GND'),(17.075,2.1625),(17.9,3.175),pos('C513','2','GND')]),
 ('GND',[(17.075,2.1625),(17.075,5.3375),pos('U507','10','GND')]),
 ('GND',[pos('U507','10','GND'),pos('U507','9','GND')]),
 ('GND',[pos('U507','10','GND'),pos('U507','11','GND')])]
ns=uuid.UUID('1a21a9f4-95da-4af7-846f-31135aa28f18');i=0
for n,pts in plan:
 for a,b in zip(pts,pts[1:]):
  t=p.PCB_TRACK(B);t.SetStart(v(a));t.SetEnd(v(b));t.SetWidth(p.FromMM(.2));t.SetLayer(p.F_Cu);t.SetNet(N[n]);i+=1;t.SetUuid(p.KIID(str(uuid.uuid5(ns,str(i)))));B.Add(t)
assert not B.Zones()
(R/'route-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
(R/'parts.json').write_bytes((D/'control-connectors-a17/parts.json').read_bytes())
p.SaveBoard(str(R/'DOCK-CENTRAL-ISO-A18.kicad_pcb'),B)
(R/'DOCK-CENTRAL-ISO-A18.kicad_pro').write_bytes((D/'control-connectors-a17/DOCK-CENTRAL-CONNECTORS-A17.kicad_pro').read_bytes())
