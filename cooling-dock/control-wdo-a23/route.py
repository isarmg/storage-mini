"""Replay only the explicitly closed WDO diagnostic path, no other routes."""
import pcbnew as p,pathlib,json,uuid
R=pathlib.Path(__file__).resolve().parent;D=R.parent/'control-j111-a21'
B=p.LoadBoard(str(D/'DOCK-CENTRAL-J111-A21.kicad_pcb'));N={n.GetNetname():n for n in B.GetNetsByNetcode().values()}
ns=uuid.UUID('d5ea3546-5d9b-4bda-9f2e-21e1a5bff023');i=0
plan=json.loads((R/'route-probe.json').read_text())['plan'];assert len(plan)==1
for q in plan:
 assert q['net']=='CTRL_WD_OK' and len(q['vias'])==2
 for layer,pts in q['segments']:
  assert layer in ('F.Cu','B.Cu')
  for a,b in zip(pts,pts[1:]):
   if a==b:continue
   t=p.PCB_TRACK(B);t.SetStart(p.VECTOR2I(*[p.FromMM(x)for x in a]));t.SetEnd(p.VECTOR2I(*[p.FromMM(x)for x in b]))
   t.SetWidth(p.FromMM(.2));t.SetLayer(p.F_Cu if layer=='F.Cu' else p.B_Cu);t.SetNet(N[q['net']]);i+=1;t.SetUuid(p.KIID(str(uuid.uuid5(ns,str(i)))));B.Add(t)
 for pt in q['vias']:
  t=p.PCB_VIA(B);t.SetPosition(p.VECTOR2I(*[p.FromMM(x)for x in pt]));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetWidth(p.FromMM(.6));t.SetDrill(p.FromMM(.3));t.SetNet(N[q['net']]);i+=1;t.SetUuid(p.KIID(str(uuid.uuid5(ns,str(i)))));B.Add(t)
p.SaveBoard(str(R/'DOCK-CENTRAL-WDO-A23.kicad_pcb'),B)
for ext in ('.kicad_pro',):
 (R/('DOCK-CENTRAL-WDO-A23'+ext)).write_bytes((D/('DOCK-CENTRAL-J111-A21'+ext)).read_bytes())
(R/'parts.json').write_bytes((D/'parts.json').read_bytes())
print('new tracks',i)
