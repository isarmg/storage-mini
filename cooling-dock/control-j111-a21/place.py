#!/usr/bin/python3
"""Native J111 top-entry candidate aligns every original routed signal pad, retaining all old copper."""
import pcbnew as p,pathlib,json,uuid,hashlib
R=pathlib.Path(__file__).resolve().parent;D=R.parent
B=p.LoadBoard(str(D/'control-fanout-a20/DOCK-CENTRAL-FANOUT-A20.kicad_pcb'));F={f.GetReference():f for f in B.GetFootprints()};B.BuildConnectivity();C=B.GetConnectivity()
old=F['J111'];lib=pathlib.Path('/usr/share/kicad/footprints/Connector_JST.pretty')
name='JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertical'
f=p.FootprintLoad(str(lib),name);assert f
f.SetFPIDAsString('Connector_JST:'+name);f.SetAttributes(old.GetAttributes());f.SetUuid(p.KIID(old.m_Uuid.AsString()));f.SetPath(old.GetPath());f.SetReference(old.GetReference())
value='BM04B-GHS-TBT TMP117 edge (top entry)';f.SetValue(value)
f.Reference().SetVisible(False);f.Value().SetVisible(False)
def v(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
f.SetPosition(v(56.2,18));f.SetOrientationDegrees(90)
oldpads=list(old.Pads());newpads=list(f.Pads())
for k in sorted({q.GetNumber()for q in oldpads}):
 oo=sorted((q for q in oldpads if q.GetNumber()==k),key=lambda q:q.GetPosition().y)
 nn=sorted((q for q in newpads if q.GetNumber()==k),key=lambda q:q.GetPosition().y)
 assert len(oo)==len(nn)
 for x,y in zip(oo,nn):
  y.SetUuid(p.KIID(x.m_Uuid.AsString()));y.SetNet(x.GetNet())
  if k!='MP':assert x.GetPosition()==y.GetPosition() and x.GetSize()==y.GetSize()
ns=uuid.UUID('0ae39b15-a507-4b8c-930d-51a63d5a9521')
for i,z in enumerate(f.GraphicalItems()):z.SetUuid(p.KIID(str(uuid.uuid5(ns,'J111:g:'+str(i)))))
for i,z in enumerate(f.GetFields()):z.SetUuid(p.KIID(str(uuid.uuid5(ns,'J111:field:'+str(i)))))
# All four moved test/harness lands prove old physical singleton before replacement.
moves={'TP336':(61.1,12.75),'TP333':(61.95,15.4),'TP335':(61.1,18.0),'TP339':(61.1,21.0)}
for r,(x,y) in moves.items():
 q=F[r];assert all(len([i for i in C.GetConnectedItems(a)if isinstance(i,p.PAD)])==1 for a in q.Pads())
 q.SetPosition(v(x,y))
B.Remove(old);B.Add(f)
P=json.loads((D/'control-fanout-a20/parts.json').read_text());a=next(a for a in P if a['ref']=='J111')
# Exact asymmetric F.Fab body x[-2.5,+1.75] at 90deg audited separately.
a.update(value=value,footprint='Connector_JST:'+name,x=56.2,y=18,gx=91.2,gy=98,angle=90,w=8.25,d=5.0,h=4.05,height=4.05,source='https://www.jst-mfg.com/product/pdf/eng/eGH.pdf#page=3',mpn='BM04B-GHS-TBT',mating_housing='GHR-04V-S',body_envelope_note='Nominal symmetric conservatively centred 8.25x5.0mm; exact asymmetric F.Fab and full plug/wire checked separately.')
for r,(x,y) in moves.items():next(a for a in P if a['ref']==r).update(x=x,y=y,gx=x+35,gy=y+80)
(R/'parts.json').write_text(json.dumps(P,indent=2)+'\n')
p.SaveBoard(str(R/'DOCK-CENTRAL-J111-A21.kicad_pcb'),B)
(R/'DOCK-CENTRAL-J111-A21.kicad_pro').write_bytes((D/'control-fanout-a20/DOCK-CENTRAL-FANOUT-A20.kicad_pro').read_bytes())
print('native library SHA256',hashlib.sha256((lib/(name+'.kicad_mod')).read_bytes()).hexdigest())
