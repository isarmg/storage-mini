#!/usr/bin/python3
"""Independent A20; preserve A19 except the seven explicitly identified A18 bypass/return tracks."""
import pcbnew as p,pathlib,json,uuid,sys
R=pathlib.Path(__file__).resolve().parent;D=R.parent
stage=next((x.split('=',1)[1]for x in sys.argv if x.startswith('--stage=')),'final');assert stage in ('final','original','local','signals')
B=p.LoadBoard(str(D/'control-observation-a19/DOCK-CENTRAL-OBSERVATION-A19.kicad_pcb'))
F={f.GetReference():f for f in B.GetFootprints()};N={n.GetNetname():n for n in B.GetNetsByNetcode().values()}
def xy(v):return tuple(p.ToMM(q)for q in v)
def pos(r,k,n):
 q=next(q for q in F[r].Pads()if q.GetNumber()==k);assert q.GetNetname()==n
 return xy(q.GetPosition())
def v(q):return p.VECTOR2I(*[p.FromMM(t)for t in q])
oldns=uuid.UUID('1a21a9f4-95da-4af7-846f-31135aa28f18')
removedids={str(uuid.uuid5(oldns,str(i)))for i in range(1,8)}
removed=[]
oldtracks=B.GetTracks()
for t in oldtracks:
 if t.m_Uuid.AsString() in removedids:
  assert t.GetLayer()==p.F_Cu and t.GetClass()=='PCB_TRACK'
  removed.append(dict(uuid=t.m_Uuid.AsString(),net=t.GetNetname(),layer=t.GetLayerName(),start=xy(t.GetStart()),end=xy(t.GetEnd()),width=p.ToMM(t.GetWidth())))
  B.Remove(t)
assert len(removed)==7 and len(B.GetTracks())==813
if stage=='final':(R/'removed-copper.json').write_text(json.dumps(sorted(removed,key=lambda d:d['uuid']),indent=2)+'\n')
cap=F['C513'];assert xy(cap.GetPosition())==(18.05,2.4)and cap.GetOrientationDegrees()==-90
cap.SetPosition(v((18.05,1.75)))
# Only A19 singleton diagnostic lands and pull-downs, no physical connector movement.
moves={'TP501':(26.4,1.1,0),'TP502':(29.3,1.1,0),'TP503':(26.4,3.4,0),
       'R511':(29.3,3.5,0),'R512':(28.0,6.3,90),'R513':(28.0,9.65,90)}
if stage=='original':moves={}
B.BuildConnectivity();C=B.GetConnectivity()
for r,(x,y,ang) in moves.items():
 f=F[r];assert all(len([i for i in C.GetConnectedItems(q)if isinstance(i,p.PAD)])==1 for q in f.Pads())
 f.SetPosition(v((x,y)));f.SetOrientationDegrees(ang)
plan=[
 ('PD_HOLD_3V3','F.Cu',[pos('U507','16','PD_HOLD_3V3'),(16.25,1.5275),(16.8025,.975),pos('C513','1','PD_HOLD_3V3')]),
 ('GND','F.Cu',[pos('U507','15','GND'),(17.75,2.1625),pos('C513','2','GND')]),
 ('GND','F.Cu',[pos('C513','2','GND'),(18.95,2.525)]),
 ('GND','F.Cu',[pos('U507','10','GND'),(17.075,5.3375)]),
 ('GND','B.Cu',[(18.95,2.525),(18.95,1.85),(16.2,1.85),(16.2,5.3375),(17.075,5.3375)]),
 ('HGATE_LOW_OBS','F.Cu',[pos('U507','14','HGATE_LOW_OBS'),(17.075,2.7975)]),
 ('DGATE_LOW_OBS','F.Cu',[pos('U507','13','DGATE_LOW_OBS'),(17.9325,3.4325),(18.05,3.55)]),
 ('HGATE_ACTIVE_OBS','F.Cu',[pos('U507','12','HGATE_ACTIVE_OBS'),(17.075,4.0675)]),
 ('HGATE_LOW_OBS','B.Cu',[(17.075,2.7975),(18.325,2.7975),(18.6525,3.125),(20.25,3.125)]),
 ('DGATE_LOW_OBS','B.Cu',[(18.05,3.55),(20.25,3.55)]),
 ('HGATE_ACTIVE_OBS','B.Cu',[(17.075,4.0675),(17.3,4.0675),(17.5,4.2675),(20.25,4.2675)])]
vias=[('GND',(18.95,2.525)),('GND',(17.075,5.3375)),('HGATE_LOW_OBS',(17.075,2.7975)),('DGATE_LOW_OBS',(18.05,3.55)),('HGATE_ACTIVE_OBS',(17.075,4.0675))]
ns=uuid.UUID('225095b7-3b13-4a1c-b949-39b2ac14f020');i=0
def add(t):
 global i;i+=1;t.SetUuid(p.KIID(str(uuid.uuid5(ns,str(i)))));B.Add(t)
L={'F.Cu':p.F_Cu,'B.Cu':p.B_Cu}
def tracks(n,l,pts):
 for a,b in zip(pts,pts[1:]):
  if tuple(a)==tuple(b):continue
  t=p.PCB_TRACK(B);t.SetStart(v(a));t.SetEnd(v(b));t.SetWidth(p.FromMM(.2));t.SetLayer(L[l]);t.SetNet(N[n]);add(t)
def via(n,q):
 t=p.PCB_VIA(B);t.SetPosition(v(q));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetWidth(p.FromMM(.6));t.SetDrill(p.FromMM(.3));t.SetNet(N[n]);add(t)
for n,l,pts in plan:tracks(n,l,pts)
for n,q in vias:via(n,q)
for filename in (('extension-plan.json','ground-plan.json')if stage=='final'else(('extension-plan.json',)if stage=='signals'else ())):
 ext=R/filename
 if ext.exists():
  for e in json.loads(ext.read_text()):
   for l,pts in e['segments']:tracks(e['net'],l,pts)
   for q in e['vias']:via(e['net'],q)
assert not B.Zones()
if stage!='final':p.SaveBoard(str(R/f'_probe-{stage}.kicad_pcb'),B);sys.exit(0)
(R/'local-plan.json').write_text(json.dumps(dict(tracks=plan,vias=vias),indent=2)+'\n')
P=json.loads((D/'control-observation-a19/parts.json').read_text());a=next(a for a in P if a['ref']=='C513');a.update(y=1.75,gy=81.75)
for r,(x,y,ang) in moves.items():next(a for a in P if a['ref']==r).update(x=x,y=y,gx=x+35,gy=y+80,angle=ang)
(R/'parts.json').write_text(json.dumps(P,indent=2)+'\n')
p.SaveBoard(str(R/'DOCK-CENTRAL-FANOUT-A20.kicad_pcb'),B)
(R/'DOCK-CENTRAL-FANOUT-A20.kicad_pro').write_bytes((D/'control-observation-a19/DOCK-CENTRAL-OBSERVATION-A19.kicad_pro').read_bytes())
