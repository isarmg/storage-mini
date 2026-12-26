"""Reproduce two explicitly rejected native route probes in temporary files; never overwrite A23."""
import pathlib,pcbnew as p,json,uuid,tempfile,subprocess,shutil
R=pathlib.Path(__file__).resolve().parent;D=R.parent/'control-j111-a21'
ns=uuid.UUID('d5ea3546-5d9b-4bda-9f2e-21e1a5bff023')
def build(plan,base):
 B=p.LoadBoard(str(D/'DOCK-CENTRAL-J111-A21.kicad_pcb'));N={n.GetNetname():n for n in B.GetNetsByNetcode().values()};i=0
 for q in plan['plan']:
  for layer,pts in q['segments']:
   for a,b in zip(pts,pts[1:]):
    if a==b:continue
    t=p.PCB_TRACK(B);t.SetStart(p.VECTOR2I(*[p.FromMM(x)for x in a]));t.SetEnd(p.VECTOR2I(*[p.FromMM(x)for x in b]))
    t.SetWidth(p.FromMM(.2));t.SetLayer(p.F_Cu if layer=='F.Cu'else p.B_Cu);t.SetNet(N[q['net']]);i+=1;t.SetUuid(p.KIID(str(uuid.uuid5(ns,str(i)))));B.Add(t)
  for pt in q['vias']:
   t=p.PCB_VIA(B);t.SetPosition(p.VECTOR2I(*[p.FromMM(x)for x in pt]));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetWidth(p.FromMM(.6));t.SetDrill(p.FromMM(.3));t.SetNet(N[q['net']]);i+=1;t.SetUuid(p.KIID(str(uuid.uuid5(ns,str(i)))));B.Add(t)
 p.SaveBoard(str(base.with_suffix('.kicad_pcb')),B)
 shutil.copyfile(D/'DOCK-CENTRAL-J111-A21.kicad_pro',base.with_suffix('.kicad_pro'))
 return i
# Temporary files in the candidate directory retain correct relative fp-lib paths, deleted on success/failure.
for label,expected in [('first',12),('second',0)]:
 plan=json.loads((R/(label+'-probe-not-adopted.json')).read_text());base=R/('_replay-rejected-'+label)
 try:
  count=build(plan,base)
  subprocess.run(['kicad-cli','pcb','drc','--format','json','--output',str(base.with_suffix('.json')),str(base.with_suffix('.kicad_pcb'))],check=True)
  q=json.loads(base.with_suffix('.json').read_text());old=json.loads((R/(label+'-drc-not-adopted.json')).read_text())
  assert len(q['violations'])==expected and len(q['unconnected_items'])==len(old['unconnected_items'])
  print(label,'unadopted',count,'copper objects,',expected,'physical DRC violations; never promoted')
 finally:
  for ext in ('.json','.kicad_pcb','.kicad_pro','.kicad_prl'):
   base.with_suffix(ext).unlink(missing_ok=True)
