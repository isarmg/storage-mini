#!/usr/bin/python3
"""Actual U306 existing local bypass only; all original copper and package geometry retained."""
import pcbnew as p,pathlib,json,uuid
R=pathlib.Path(__file__).resolve().parent;D=R.parent
B=p.LoadBoard(str(D/'control-iso-a18/DOCK-CENTRAL-ISO-A18.kicad_pcb'));F={f.GetReference():f for f in B.GetFootprints()};N={n.GetNetname():n for n in B.GetNetsByNetcode().values()}
B.BuildConnectivity();C=B.GetConnectivity();cap=F['C1306'];assert all(len([i for i in C.GetConnectedItems(q)if isinstance(i,p.PAD)])==1 for q in cap.Pads())
cap.SetOrientationDegrees(180)
def pos(r,k,n):
 q=next(q for q in F[r].Pads()if q.GetNumber()==k);assert q.GetNetname()==n
 return tuple(p.ToMM(v)for v in q.GetPosition())
def v(q):return p.VECTOR2I(*[p.FromMM(t)for t in q])
plan=[
 ('PD_HOLD_3V3',[pos('U306','5','PD_HOLD_3V3'),(66.25,8.0),(66.25,9.2),(65.275,10.175),pos('C1306','1','PD_HOLD_3V3')]),
 ('GND',[pos('U306','2','GND'),(64.5,8.0),(64.5,9.7),(63.725,10.475),pos('C1306','2','GND')])]
ns=uuid.UUID('6b9779e7-9105-4f2f-8ebe-1e10dba87a20');i=0
for n,pts in plan:
 for a,b in zip(pts,pts[1:]):
  t=p.PCB_TRACK(B);t.SetStart(v(a));t.SetEnd(v(b));t.SetWidth(p.FromMM(.2));t.SetLayer(p.F_Cu);t.SetNet(N[n]);i+=1;t.SetUuid(p.KIID(str(uuid.uuid5(ns,str(i)))));B.Add(t)
assert not B.Zones()
(R/'route-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
P=json.loads((D/'control-iso-a18/parts.json').read_text());next(a for a in P if a['ref']=='C1306')['angle']=180
(R/'parts.json').write_text(json.dumps(P,indent=2)+'\n')
p.SaveBoard(str(R/'DOCK-CENTRAL-OBSERVATION-A19.kicad_pcb'),B)
(R/'DOCK-CENTRAL-OBSERVATION-A19.kicad_pro').write_bytes((D/'control-iso-a18/DOCK-CENTRAL-ISO-A18.kicad_pro').read_bytes())
