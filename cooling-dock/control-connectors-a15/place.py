#!/usr/bin/python3
"""J118 BM07B top-entry replacement at unchanged centre; no tracks or net changes."""
import pcbnew as p,pathlib,json,uuid,hashlib
R=pathlib.Path(__file__).resolve().parent;D=R.parent
B=p.LoadBoard(str(D/'control-watchdog-a14/DOCK-CENTRAL-WATCHDOG-A14.kicad_pcb'))
old=next(f for f in B.GetFootprints()if f.GetReference()=='J118')
P=json.loads((D/'control-watchdog-a14/parts.json').read_text());a=next(a for a in P if a['ref']=='J118')
lib=pathlib.Path('/usr/share/kicad/footprints/Connector_JST.pretty')
name='JST_GH_BM07B-GHS-TBT_1x07-1MP_P1.25mm_Vertical'
f=p.FootprintLoad(str(lib),name);assert f
f.SetFPIDAsString('Connector_JST:'+name);f.SetAttributes(old.GetAttributes());f.SetUuid(p.KIID(old.m_Uuid.AsString()));f.SetPath(old.GetPath());f.SetReference(old.GetReference())
value='BM07B-GHS-TBT External watchdog + hard interlock candidate';f.SetValue(value)
f.Reference().SetVisible(False);f.Value().SetVisible(False)
f.SetPosition(old.GetPosition());f.SetOrientationDegrees(180)
# preserve every pad identity by pin number; non-electric mounting pads paired by physical X order.
oldpads=list(old.Pads());newpads=list(f.Pads())
for k in sorted({q.GetNumber()for q in oldpads}):
 oo=sorted((q for q in oldpads if q.GetNumber()==k),key=lambda q:q.GetPosition().x)
 nn=sorted((q for q in newpads if q.GetNumber()==k),key=lambda q:q.GetPosition().x)
 assert len(oo)==len(nn)
 for x,y in zip(oo,nn):y.SetUuid(p.KIID(x.m_Uuid.AsString()));y.SetNet(x.GetNet())
ns=uuid.UUID('f1646d0e-2201-4bbc-bcfe-41f056a5f525')
for i,z in enumerate(f.GraphicalItems()):z.SetUuid(p.KIID(str(uuid.uuid5(ns,'J118:g:'+str(i)))))
# Standard property UUIDs explicitly deterministic; no stale graphical UUID reuse from side-entry manufacturer geometry.
for i,z in enumerate(f.GetFields()):z.SetUuid(p.KIID(str(uuid.uuid5(ns,'J118:field:'+str(i)))))
B.Remove(old);B.Add(f)
a.update(dict(value=value,footprint='Connector_JST:'+name,angle=180,w=12.0,d=5.0,h=4.05,height=4.05,source='https://www.jst-mfg.com/product/pdf/eng/eGH.pdf#page=3',mpn='BM07B-GHS-TBT',mating_housing='GHR-07V-S',body_envelope_note='Symmetric 12x5mm conservative centred header box covers actual 12x4.25mm asymmetric F.Fab body; actual top-entry catalogue height4.05mm. Full preengagement and wire path separate.'))
(R/'parts.json').write_text(json.dumps(P,indent=2)+'\n')
p.SaveBoard(str(R/'DOCK-CENTRAL-CONNECTORS-A15.kicad_pcb'),B)
(R/'DOCK-CENTRAL-CONNECTORS-A15.kicad_pro').write_bytes((D/'control-watchdog-a14/DOCK-CENTRAL-WATCHDOG-A14.kicad_pro').read_bytes())
print('native library footprint SHA256',hashlib.sha256((lib/(name+'.kicad_mod')).read_bytes()).hexdigest())
