"""BQ25756 local sensing, bias bypass, TS divider and bootstrap capacitor networks.
Unreleased: local Kelvin sensing and partial power copper connected; gate connections, enable rail, external driver supply, battery NTC and full system ground remain unassigned.
"""
from collections import Counter
import math
import pcbnew as p
import charge_power as power
# Components flipped to back: confirm pad directions in generated board.
SCHEME={
 'CHG_BTST1':(('U5','26'),('C211','1')),
 'CHG_SW1':(('U5','28'),('C211','2')),
 'CHG_BTST2':(('U5','20'),('C214','2')),
 'CHG_SW2':(('U5','18'),('C214','1')),
 'CHG_VAC':(('U5','32'),('U5','33'),('C222','1'),('R227','2')),
 'CHG_ACUV':(('U5','34'),('R227','1'),('R228','1')),
 'CHG_ACOV':(('U5','35'),('R228','2'),('R229','2')),
 'CHG_FSW':(('U5','36'),('R220','1')),
 'CHG_ICHG':(('U5','9'),('R221','1')),
 'CHG_ILIM':(('U5','10'),('R222','1')),
 'CHG_ACP':(('U5','30'),('C215','1'),('R215','1'),('C220','2')),
 'CHG_ACN':(('U5','29'),('C215','2'),('R215','2')),
 'CHG_SRN':(('U5','13'),('C216','1'),('R216','1'),('R224','1')),
 'CHG_SRP':(('U5','14'),('C216','2'),('R216','2'),('C221','1')),
 'CHG_REGN':(('U5','24'),('C212','1'),('R225','1')),
 'CHG_DRV_SUP':(('U5','23'),('C213','2')),
 'CHG_TS':(('U5','8'),('R225','2'),('R226','1')),
 'CHG_FB':(('U5','12'),('R223','2'),('R224','2')),
 'CHG_FBG':(('U5','11'),('R223','1')),
 'CHG_PGND':(('U5','17'),('U5','22'),('U5','37'),('R220','2'),('R221','2'),('R222','2'),('C220','1'),('C221','2'),('C212','2'),('C213','1'),('R226','2'),('C222','2'),('R229','1')),
}
for net, keys in power.SCHEME.items(): SCHEME[net] = SCHEME.get(net, ()) + keys
FBG_VIA=(25.4,93.1)
FB_VIA=(26.65,93.65)
FSW_VIA=(26.7,85.15)
ICHG_VIA=(25.35,91.30)
ILIM_VIA=(25.70,92.15)
GROUND_VIAS=((29.0,88.0),(28.5,90.65),(28.5,91.45),(29.75,88.0),(29.75,89.1),(29.75,90.2))
# Filled/capped via-in-pad at the manufacturer's pad center, independent of future power copper.
KELVIN={
 'CHG_ACP':((20.715,79.3),(29.725,83.4)),
 'CHG_ACN':((26.605,79.3),(31.275,83.4)),
 'CHG_SRN':((20.655,98.15),(27.725,95.2)),
 'CHG_SRP':((25.945,98.15),(29.275,95.2)),
}
CM_GROUND_VIAS=((26.65,83.4),(32.35,95.2))
BIAS_GROUND_VIAS=((34.075,88.3),(34.075,91.35),(25.05,87.55))
TS_VIA=(25.7,89.9)
REGN_VIAS=((32.525,89.05),(25.7,88.5))
INPUT_VIAS={
 'CHG_VAC':((28.1,84.4),(25.35,83.3)),
 'CHG_ACUV':((28.2,85.8),(25.35,82.1)),
 'CHG_ACOV':((27.35,85.65),(25.35,84.45)),
}
PLANE=power.PLANE
def pads(board):
 return {(f.GetReference(),z.GetNumber()):z for f in board.GetFootprints() for z in f.Pads() if z.GetNumber() and (z.IsOnLayer(p.F_Cu) or z.IsOnLayer(p.B_Cu))}
def um(q):return (p.ToMM(q.x),p.ToMM(q.y))
def mm(q):return p.VECTOR2I(p.FromMM(q[0]),p.FromMM(q[1]))
def paths(port):
 def pad(r,n):return um(port[(r,str(n))].GetPosition())
 # Backside pad 1/2 direction verified before routing (may be mirrored).
 return (
 ('FSW top','CHG_FSW',p.F_Cu,.20,[pad('U5',36),(27.25,86.5),(26.55,85.8),(26.55,85.3),FSW_VIA]),
 ('FSW back','CHG_FSW',p.B_Cu,.20,[FSW_VIA,pad('R220',1)]),
 ('FSW return','CHG_PGND',p.B_Cu,.20,[pad('R220',2),(25.05,87.55)]),
 ('ICHG top','CHG_ICHG',p.F_Cu,.20,[pad('U5',9),ICHG_VIA]),
 ('ICHG back','CHG_ICHG',p.B_Cu,.20,[ICHG_VIA,pad('R221',1)]),
 ('ICHG return','CHG_PGND',p.B_Cu,.20,[pad('R221',2),(28.2,90.95),GROUND_VIAS[1]]),
 ('ILIM top','CHG_ILIM',p.F_Cu,.20,[pad('U5',10),(26.05,91.8),ILIM_VIA]),
 ('ILIM back','CHG_ILIM',p.B_Cu,.20,[ILIM_VIA,pad('R222',1)]),
 ('ILIM return','CHG_PGND',p.B_Cu,.20,[pad('R222',2),(27.8,92.15),GROUND_VIAS[2]]),
 ('ACP local','CHG_ACP',p.F_Cu,.20,[pad('U5',30),(30.25,85.75),pad('C215',1)]),
 ('ACN local','CHG_ACN',p.F_Cu,.20,[pad('U5',29),(30.75,85.75),pad('C215',2)]),
 ('SRN local','CHG_SRN',p.F_Cu,.20,[pad('U5',13),(28.25,93.0),pad('C216',1)]),
 ('SRP local','CHG_SRP',p.F_Cu,.20,[pad('U5',14),(28.75,93.0),pad('C216',2)]),
 ('ACP cap via','CHG_ACP',p.F_Cu,.20,[pad('C215',1),KELVIN['CHG_ACP'][1]]),
 ('ACN cap via','CHG_ACN',p.F_Cu,.20,[pad('C215',2),KELVIN['CHG_ACN'][1]]),
 ('SRN cap via','CHG_SRN',p.F_Cu,.20,[pad('C216',1),KELVIN['CHG_SRN'][1]]),
 ('SRP cap via','CHG_SRP',p.F_Cu,.20,[pad('C216',2),KELVIN['CHG_SRP'][1]]),
 ('ACP Kelvin','CHG_ACP',p.B_Cu,.20,[KELVIN['CHG_ACP'][0],(22.0,80.585),(26.6,80.585),(28.5,82.485),(28.81,82.485),KELVIN['CHG_ACP'][1]]),
 ('ACN Kelvin','CHG_ACN',p.B_Cu,.20,[KELVIN['CHG_ACN'][0],(27.89,80.585),(29.79,82.485),(30.36,82.485),KELVIN['CHG_ACN'][1]]),
 ('SRN Kelvin','CHG_SRN',p.B_Cu,.20,[KELVIN['CHG_SRN'][0],(22.0,96.805),(26.12,96.805),KELVIN['CHG_SRN'][1]]),
 ('SRP Kelvin','CHG_SRP',p.B_Cu,.20,[KELVIN['CHG_SRP'][0],(26.775,97.32),(27.155,97.32),KELVIN['CHG_SRP'][1]]),
 ('ACP CM','CHG_ACP',p.B_Cu,.20,[KELVIN['CHG_ACP'][1],pad('C220',2)]),
 ('ACP CM return','CHG_PGND',p.B_Cu,.20,[pad('C220',1),CM_GROUND_VIAS[0]]),
 ('SRP CM','CHG_SRP',p.B_Cu,.20,[KELVIN['CHG_SRP'][1],pad('C221',1)]),
 ('SRP CM return','CHG_PGND',p.B_Cu,.20,[pad('C221',2),CM_GROUND_VIAS[1]]),
 ('FBG escape','CHG_FBG',p.F_Cu,.20,[pad('U5',11),(26.9,92.8),(25.7,92.8),FBG_VIA]),
 ('FB escape','CHG_FB',p.F_Cu,.20,[pad('U5',12),(27.75,93.0),(27.55,93.2),(27.1,93.2),FB_VIA]),
 ('FBG return','CHG_FBG',p.B_Cu,.20,[FBG_VIA,pad('R223',1)]),
 ('FB lower','CHG_FB',p.B_Cu,.20,[FB_VIA,pad('R223',2)]),
 ('FB upper','CHG_FB',p.B_Cu,.20,[pad('R224',2),(24.25,95.425),(25.8,95.425),pad('R223',2)]),
 ('FB battery','CHG_SRN',p.B_Cu,.20,[KELVIN['CHG_SRN'][0],(20.655,96.2),(21.955,94.9),pad('R224',1)]),
 ('REGN local','CHG_REGN',p.F_Cu,.22,[pad('U5',24),(32.275,89.3),pad('C212',1)]),
 ('REGN return','CHG_PGND',p.F_Cu,.25,[pad('C212',2),BIAS_GROUND_VIAS[0]]),
 ('DRV_SUP local','CHG_DRV_SUP',p.F_Cu,.22,[pad('U5',23),(32.075,89.8),(32.525,90.45),pad('C213',2)]),
 ('DRV_SUP return','CHG_PGND',p.F_Cu,.25,[pad('C213',1),BIAS_GROUND_VIAS[1]]),
 ('TS escape','CHG_TS',p.F_Cu,.20,[pad('U5',8),(26.0,90.8),(26.0,90.2),TS_VIA]),
 ('TS back','CHG_TS',p.B_Cu,.20,[TS_VIA,pad('R226',1)]),
 ('TS divider','CHG_TS',p.B_Cu,.20,[pad('R225',2),(27.11,88.8),pad('R226',1)]),
 ('TS ground','CHG_PGND',p.B_Cu,.20,[pad('R226',2),(28.2,89.7),(28.5,90.0),GROUND_VIAS[1]]),
 ('TS REGN back','CHG_REGN',p.B_Cu,.20,[REGN_VIAS[1],pad('R225',1)]),
 ('TS REGN feed','CHG_REGN',p.In2_Cu,.20,[REGN_VIAS[0],(31.75,88.275),(31.75,86.75),(31.4,86.4),(25.7,86.4),REGN_VIAS[1]]),
 ('BTST1 local','CHG_BTST1',p.F_Cu,.20,[pad('U5',26),(32.0,88.3),(32.35,87.95),pad('C211',1)]),
 ('SW1 local','CHG_SW1',p.F_Cu,.20,[pad('U5',28),(31.95,87.3),(32.35,86.9),pad('C211',2)]),
 ('BTST2 local','CHG_BTST2',p.F_Cu,.20,[pad('U5',20),(31.95,91.3),(32.45,91.8),pad('C214',2)]),
 ('SW2 local','CHG_SW2',p.F_Cu,.20,[pad('U5',18),(30.75,93.0),(31.1,93.35),(32.23,93.35),pad('C214',1)]),
 # VAC data-sheet bias pins joined; no connection to either Kelvin input.
 ('VAC pin bus','CHG_VAC',p.F_Cu,.20,[pad('U5',32),pad('U5',33)]),
 ('VAC bypass','CHG_VAC',p.F_Cu,.20,[pad('U5',33),(28.75,86.4),(29.0,86.15),(29.0,85.35),(28.95,85.3),(28.95,84.775),pad('C222',1)]),
 ('VAC tap','CHG_VAC',p.F_Cu,.20,[pad('C222',1),(28.05,84.45),INPUT_VIAS['CHG_VAC'][0]]),
 ('VAC return','CHG_PGND',p.F_Cu,.20,[pad('C222',2),(26.825,83.225),CM_GROUND_VIAS[0]]),
 ('ACUV escape','CHG_ACUV',p.F_Cu,.20,[pad('U5',34),(28.25,85.85),INPUT_VIAS['CHG_ACUV'][0]]),
 ('ACOV escape','CHG_ACOV',p.F_Cu,.20,[pad('U5',35),(27.75,86.3),(27.35,85.9),INPUT_VIAS['CHG_ACOV'][0]]),
 # Short local DC-sense routing on inner copper, away from the switch bank.
 ('VAC inner','CHG_VAC',p.In2_Cu,.20,[INPUT_VIAS['CHG_VAC'][0],(27.8,84.1),(25.95,84.1),(25.35,83.5),INPUT_VIAS['CHG_VAC'][1]]),
 ('ACUV inner','CHG_ACUV',p.In2_Cu,.20,[INPUT_VIAS['CHG_ACUV'][0],(29.0,85.0),(29.0,82.8),(28.3,82.1),INPUT_VIAS['CHG_ACUV'][1]]),
 ('ACOV inner','CHG_ACOV',p.In2_Cu,.20,[INPUT_VIAS['CHG_ACOV'][0],(27.22,85.78),(26.0,85.78),(25.35,85.13),INPUT_VIAS['CHG_ACOV'][1]]),
 ('VAC divider feed','CHG_VAC',p.B_Cu,.20,[INPUT_VIAS['CHG_VAC'][1],(25.05,83.0),pad('R227',2)]),
 ('ACUV divider feed','CHG_ACUV',p.B_Cu,.20,[INPUT_VIAS['CHG_ACUV'][1],(23.575,82.1),pad('R227',1)]),
 ('ACUV divider','CHG_ACUV',p.B_Cu,.20,[pad('R227',1),(22.675,83.985),pad('R228',1)]),
 ('ACOV divider feed','CHG_ACOV',p.B_Cu,.20,[INPUT_VIAS['CHG_ACOV'][1],(24.16,84.45),pad('R228',2)]),
 ('ACOV divider','CHG_ACOV',p.B_Cu,.20,[INPUT_VIAS['CHG_ACOV'][1],(25.91,85.01),pad('R229',2)]),
 ('window return','CHG_PGND',p.B_Cu,.20,[pad('R229',1),(24.89,87.39),BIAS_GROUND_VIAS[2]]),
 ('PGND17','CHG_PGND',p.F_Cu,.22,[pad('U5',17),(30.25,91.65)]),
 ('PGND22','CHG_PGND',p.F_Cu,.22,[pad('U5',22),(30.55,90.3)]),
 ) + power.paths(port, um)
def apply(board):
 port=pads(board);nets={}
 for name,keys in SCHEME.items():
  n=p.NETINFO_ITEM(board,name);board.Add(n);nets[name]=n
  for key in keys:
   assert not port[key].GetNetCode(),key
   port[key].SetNet(n)
 for _,net,layer,width,pts in paths(port):
  for a,b in zip(pts,pts[1:]):
   if a==b:continue
   t=p.PCB_TRACK(board);t.SetLayer(layer);t.SetNet(nets[net]);t.SetWidth(p.FromMM(width));t.SetStart(mm(a));t.SetEnd(mm(b));board.Add(t)
 for net,positions in [('CHG_TS',(TS_VIA,)),('CHG_REGN',REGN_VIAS),('CHG_FB',(FB_VIA,)),('CHG_FBG',(FBG_VIA,)),('CHG_FSW',(FSW_VIA,)),('CHG_ICHG',(ICHG_VIA,)),('CHG_ILIM',(ILIM_VIA,)),('CHG_PGND',GROUND_VIAS+CM_GROUND_VIAS+BIAS_GROUND_VIAS)]+list(KELVIN.items())+list(INPUT_VIAS.items())+list(power.VIAS.items()):
  for xy in positions:
   v=p.PCB_VIA(board);v.SetPosition(mm(xy));v.SetViaType(p.VIATYPE_THROUGH);v.SetWidth(p.FromMM(.6));v.SetDrill(p.FromMM(.3));v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNet(nets[net]);board.Add(v)
 z=p.ZONE(board);z.SetLayer(p.In1_Cu);z.SetNet(nets['CHG_PGND']);z.SetLocalClearance(p.FromMM(.5));z.SetMinThickness(p.FromMM(.2));z.SetPadConnection(p.ZONE_CONNECTION_FULL)
 a=z.Outline();a.NewOutline()
 for x,y in PLANE:a.Append(p.FromMM(x),p.FromMM(y))
 board.Add(z);board.BuildConnectivity();p.ZONE_FILLER(board).Fill(board.Zones())
def verify(board):
 port=pads(board);expected={key:name for name,keys in SCHEME.items() for key in keys}
 actual={key:z.GetNetname() for key,z in port.items() if z.GetNetname() in SCHEME}
 assert actual==expected,(actual,expected)
 def q(xy):pt=mm(xy);return (pt.x,pt.y)
 def edge(net,layer,width,a,b):return (net,layer,p.FromMM(width),*sorted((q(a),q(b))))
 wanted=Counter(edge(net,layer,width,a,b) for _,net,layer,width,pts in paths(port) for a,b in zip(pts,pts[1:]) if a!=b)
 traces=[t for t in board.GetTracks() if not isinstance(t,p.PCB_VIA) and t.GetNetname() in SCHEME]
 got=Counter(edge(t.GetNetname(),t.GetLayer(),p.ToMM(t.GetWidth()),um(t.GetStart()),um(t.GetEnd())) for t in traces)
 assert got==wanted,(got-wanted,wanted-got)
 vias=[v for v in board.GetTracks() if isinstance(v,p.PCB_VIA) and v.GetNetname() in SCHEME]
 assert Counter((v.GetNetname(),um(v.GetPosition())) for v in vias)==Counter([('CHG_TS',TS_VIA),*(('CHG_REGN',xy) for xy in REGN_VIAS),('CHG_FB',FB_VIA),('CHG_FBG',FBG_VIA),('CHG_FSW',FSW_VIA),('CHG_ICHG',ICHG_VIA),('CHG_ILIM',ILIM_VIA)]+[('CHG_PGND',xy) for xy in GROUND_VIAS+CM_GROUND_VIAS+BIAS_GROUND_VIAS]+[(net,xy) for net,vv in list(KELVIN.items())+list(INPUT_VIAS.items())+list(power.VIAS.items()) for xy in vv])
 assert all(v.GetWidth(p.F_Cu)==p.FromMM(.6) and v.GetDrillValue()==p.FromMM(.3) for v in vias)
 z,=[z for z in board.Zones() if z.GetNetname()=='CHG_PGND']
 assert z.GetLayer()==p.In1_Cu and z.IsFilled()
 fill=z.GetFilledPolysList(p.In1_Cu)
 assert all(fill.Contains(mm(xy)) for xy in GROUND_VIAS+CM_GROUND_VIAS+BIAS_GROUND_VIAS+power.PGND_VIAS)
 assert all(not fill.Contains(mm(xy)) for xy in (FSW_VIA,ICHG_VIA,ILIM_VIA))
 for net,ref,n in [('CHG_ACP','R215','1'),('CHG_ACN','R215','2'),('CHG_SRN','R216','1'),('CHG_SRP','R216','2')]:
  assert um(port[(ref,n)].GetPosition())==KELVIN[net][0]
 assert all(port[('U5','37')].GetBoundingBox().Contains(mm(xy)) for xy in GROUND_VIAS)
 return {'traces':len(traces),'vias':len(vias),'In1_ground_mm2':round(z.GetFilledArea()/p.FromMM(1)**2,4),**{n:round(sum(math.dist(a,b) for a,b in zip(pts,pts[1:])),4) for n,_,_,_,pts in paths(port)}}
