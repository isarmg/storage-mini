#!/usr/bin/python3
import pathlib,json,pcbnew as p,collections
R=pathlib.Path(__file__).resolve().parent;D=R.parent/'integrated-power-study';out={}
def outline(b):
 return sorted((int(x.GetShape()),tuple((p.ToMM(y.x),p.ToMM(y.y))for y in [x.GetStart(),x.GetEnd()]),round(p.ToMM(x.GetRadius()),6) if x.GetShape()==p.SHAPE_T_ARC else None) for x in b.GetDrawings() if x.GetLayer()==p.Edge_Cuts)
for g,o,n in [('central','DOCK-CENTRAL-A2','DOCK-CENTRAL-A3'),('auxiliary','DOCK-AUX-INTEGRATED-A2','DOCK-AUX-INTEGRATED-A3')]:
 a=p.LoadBoard(str(D/g/(o+'.kicad_pcb')));b=p.LoadBoard(str(R/g/(n+'.kicad_pcb')));assert outline(a)==outline(b)
 A={f.GetReference():f for f in a.GetFootprints()};B={f.GetReference():f for f in b.GetFootprints()};assert set(A)<=set(B);changed={}
 for r,z in A.items():
  k=B[r];assert z.GetPosition()==k.GetPosition() and z.GetOrientationDegrees()==k.GetOrientationDegrees()and z.GetFPID().GetLibItemName()==k.GetFPID().GetLibItemName(),r
  old={x.GetNumber():x.GetNetname()for x in z.Pads()};new={x.GetNumber():x.GetNetname()for x in k.Pads()};assert old.keys()==new.keys()
  diff={pin:[old[pin],new[pin]]for pin in old if old[pin]!=new[pin]}
  if diff:changed[r]=diff
 assert not b.GetTracks() and not b.Zones()
 out[g]={'old':len(A),'new':len(B),'added':len(B)-len(A),'old_positions_and_outline_exact':True,'explicit_old_pad_net_changes':changed}
(R/'revision-verification.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
