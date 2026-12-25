#!/usr/bin/python3
"""Independent, unpowered low-voltage SWD routing candidate. No new high-voltage copper."""
import pcbnew as p, pathlib, uuid, json
R=pathlib.Path(__file__).resolve().parent
B=p.LoadBoard(str(R.parent/'pp3-gate-a5/DOCK-CENTRAL-PP3-GATE-A5.kicad_pcb'))
F={f.GetReference():f for f in B.GetFootprints()}
N={n.GetNetname():n for n in B.GetNetsByNetcode().values()}
def pos(ref,num):
 a=next(a for a in F[ref].Pads() if a.GetNumber()==str(num))
 return tuple(p.ToMM(v) for v in a.GetPosition())
def V(pt):return p.VECTOR2I(*[p.FromMM(q) for q in pt])
# Isolated candidate moves only U101 and internal J119 to open a safe low-voltage escape corridor.
moves={'U101':(1.5,.75),'J119':(0,.75)}
for ref,(dx,dy) in moves.items():
 f=F[ref];old=tuple(p.ToMM(v) for v in f.GetPosition());f.SetPosition(V((old[0]+dx,old[1]+dy)))
parts=json.loads((R.parent/'pp3-gate-a5/parts.json').read_text())
for x in parts:
 if x['ref'] in moves:
  dx,dy=moves[x['ref']]
  for k,d in [('x',dx),('gx',dx),('y',dy),('gy',dy)]:x[k]+=d
(R/'parts.json').write_text(json.dumps(parts,indent=2)+'\n')
ns=uuid.UUID('5329b397-b8bc-4fe1-98c1-eaeb67762fc3'); i=0
def identify(item):
 global i
 i+=1
 item.SetUuid(p.KIID(str(uuid.uuid5(ns,str(i)))))
 B.Add(item)
def route(n,layer,*pts,w=.2):
 for a,b in zip(pts,pts[1:]):
  if a==b:continue
  t=p.PCB_TRACK(B); t.SetStart(V(a));t.SetEnd(V(b));t.SetWidth(p.FromMM(w));t.SetLayer(layer);t.SetNet(N[n]);identify(t)
def via(n,pt):
 t=p.PCB_VIA(B);t.SetPosition(V(pt));t.SetViaType(p.VIATYPE_THROUGH);t.SetLayerPair(p.F_Cu,p.B_Cu);t.SetWidth(p.FromMM(.6));t.SetDrill(p.FromMM(.3));t.SetNet(N[n]);identify(t)
FT=p.F_Cu;BK=p.B_Cu
# Two debug signals complete to actual MCU pads. The route passes outside the floating diagnostic body
# with the right descending corridor x39+ rather than crossing under C506/C507/U501.
n='CTRL_SWDIO';s=(15.375,12.55);e=(38.8,27.5)
route(n,FT,pos('J102',2),s);via(n,s);route(n,BK,s,(15.375,11.8),(16.175,11),(39.2,11),(40,11.8),(40,26.3),(38.8,27.5));via(n,e);route(n,FT,e,pos('U101',35))
n='CTRL_SWCLK';s=(16.625,12.55);e=(38.1,26.5)
route(n,FT,pos('J102',3),s);via(n,s);route(n,BK,s,(17.375,12.55),(18.2,11.725),(38.5,11.725),(39.3,12.525),(39.3,25.3),(38.1,26.5));via(n,e);route(n,FT,e,(37.6,26.5),(37.1,27.0),pos('U101',36))
# Header reference and return start at the existing regulated input; the local MCU power group is completed below.
n='CTRL_3V3';s=(7.375,6.95);e=(14.125,12.55)
route(n,FT,pos('J101',1),s);via(n,s);route(n,BK,s,(7.375,8.8),(11.125,12.55),e);via(n,e);route(n,FT,e,pos('J102',1))
n='GND';s=(8.625,6.95);e=(17.875,15.75)
route(n,FT,pos('J101',2),s);via(n,s);route(n,BK,s,(8.625,8.1),(11.5,10.975),(13.75,10.975),(14.75,11.975),(14.75,14.9),(15.55,15.75),(17.875,15.75));via(n,e);route(n,FT,e,pos('J102',4))
# Actual QFN local same-net supply pin ties and VSS to exposed ground pad, no adjacent floating copper.
route('CTRL_3V3',FT,pos('U101',4),pos('U101',5),pos('U101',6))
route('GND',FT,pos('U101',7),(30.8,30.0),(31.05,29.75))
# Local existing regulator-input capacitor bank, outside floating island.
n='CTRL_3V3';s=(14.125,16.5);e=(24.25,21.9)
route(n,FT,pos('J102',1),s);via(n,s);route(n,BK,s,(22.75,16.5),(24.25,18),(24.25,21.9));via(n,e)
route(n,FT,e,pos('C102',1),(25.15,23.53),pos('C101',1),pos('C103',1))
n='GND';s=(17.875,15.75);e=(28,21.9)
route(n,BK,s,(26.5,15.75),(28,17.25),(28,21.9));via(n,e)
route(n,FT,e,pos('C102',2),(27.05,23.53),pos('C101',2),(26.58,24.25),(27.08,24.75),(27.25,24.75));via(n,(27.25,24.75))
# Connect VDD/VDDA, VBAT, VREF+ and return from existing C103 after the MCU moved.
# Ground via and tracks lie outside the floating U504/R510 area, never via-in-pad.
n='CTRL_3V3';route(n,FT,pos('C103',1),(25.62,25.35),(28.6,25.35),(29.3,26.05),(29.3,28.5),pos('U101',4))
n='GND';s=(27.65,26.1);e=(28.8,30.05)
route(n,FT,pos('C103',2),s);via(n,s)
route(n,BK,(27.25,24.75),(27.25,25.7),s);route(n,BK,s,(28.8,27.25),(28.8,30.05));via(n,e)
route(n,FT,e,(29.2,30.05),(29.25,30.0),pos('U101',7))
assert len(B.Zones())==0
p.SaveBoard(str(R/'DOCK-CENTRAL-CTRL-A8.kicad_pcb'),B)
# KiCad may serialize project filename/sheet metadata as a side effect; preserve the source rule bytes.
(R/'DOCK-CENTRAL-CTRL-A8.kicad_pro').write_bytes((R.parent/'pp3-gate-a5/DOCK-CENTRAL-PP3-GATE-A5.kicad_pro').read_bytes())
