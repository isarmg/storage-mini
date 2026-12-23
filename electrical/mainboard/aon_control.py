"""Physical local LM5165Y always-on converter; upstream protective inputs and downstream load unassigned."""
import pcbnew as p
from collections import Counter
SCHEME={
 'AON_IN':(('D1','1'),('D2','1'),('U38','2'),('U38','7'),('C450','1')),
 'AON_GND':(('U38','3'),('U38','10'),('U38','11'),('C450','2'),('C451','2'),('C452','2'),('R451','2')),
 'AON_SW':(('U38','1'),('L14','2')),
 'AON_3V3':(('U38','8'),('L14','1'),('R450','1'),('R452','1')),
 'AON_COUT_ESR':(('R450','2'),('C451','1')),
 'AON_SS':(('U38','4'),('C452','1')),
 'AON_RT':(('U38','5'),('R451','1')),
 'AON_PGOOD':(('U38','6'),('R452','2')),
}
def pads(board):
 return {(f.GetReference(),z.GetNumber()):z for f in board.GetFootprints() for z in f.Pads() if z.GetNumber()}
def xy(q):return tuple(round(p.ToMM(v),6) for v in q)
def mm(q):return p.VECTOR2I(round(q[0]*1_000_000),round(q[1]*1_000_000))
# Frozen local routing; exact placement coordinates in mm.
ROUTES=(
 ('AON_SW', 0, 0.2, [(58.0, 110.15), (58.05, 111.75), (59.0, 112.8725)]),
 ('AON_COUT_ESR', 0, 0.2, [(64.69, 112.9), (63.25, 114.4)]),
 ('AON_IN', 0, 0.3, [(57.6, 104.65), (61.35, 104.95)]),
 ('AON_GND', 0, 0.2, [(59.0, 110.15), (59.0, 108.75)]),
 ('AON_GND', 0, 0.2, [(58.0, 107.35), (58.1, 107.9), (59.0, 108.75)]),
 ('AON_IN', 0, 0.2, [(58.5, 110.15), (58.6, 110.75), (58.8, 110.95)]),
 ('AON_SS', 0, 0.2, [(59.5, 110.15), (59.6, 110.9)]),
 ('AON_RT', 0, 0.2, [(60.0, 110.15), (60.25, 110.8), (60.55, 111.75)]),
 ('AON_3V3', 0, 0.2, [(59.0, 107.35), (58.9, 106.8), (58.7, 106.55)]),
 ('AON_IN', 0, 0.2, [(59.5, 107.35), (59.5, 106.6)]),
 ('AON_PGOOD', 0, 0.2, [(60.0, 107.35), (60.45, 107.35)]),
 ('AON_IN', 0, 0.25, [(57.6, 104.65), (57.6, 105.85)]),
 ('AON_IN', 0, 0.25, [(62.3, 110.625), (62.0, 111.5)]),
 ('AON_GND', 0, 0.2, [(62.3, 107.675), (62.0, 108.55)]),
 ('AON_GND', 0, 0.2, [(65.15, 114.4), (65.95, 114.4)]),
 ('AON_GND', 0, 0.2, [(56.58, 109.0), (56.6, 108.35)]),
 ('AON_GND', 0, 0.2, [(63.71, 112.7), (63.7, 112.05)]),
 ('AON_3V3', 0, 0.2, [(59.0, 117.3275), (58.25, 118.2)]),
 ('AON_3V3', 0, 0.2, [(65.71, 112.9), (66.3, 112.9)]),
 ('AON_3V3', 0, 0.2, [(64.79, 108.1), (64.2, 108.1)]),
 ('AON_SS', 0, 0.2, [(55.62, 109.0), (55.6, 108.25)]),
 ('AON_RT', 0, 0.2, [(62.69, 112.7), (62.3, 113.35)]),
 ('AON_PGOOD', 0, 0.2, [(65.81, 108.1), (66.4, 108.1)]),
 ('AON_IN', 6, 0.25, [(58.8, 110.95), (59.0, 110.55), (59.25, 110.3), (59.4, 110.25), (60.0, 110.25), (62.0, 111.5)]),
 ('AON_IN', 6, 0.25, [(58.8, 110.95), (59.65, 108.95), (59.5, 106.6)]),
 ('AON_IN', 6, 0.25, [(59.5, 106.6), (59.3, 106.2), (59.05, 105.95), (58.9, 105.9), (57.6, 105.85)]),
 ('AON_3V3', 8, 0.25, [(58.7, 106.55), (58.9, 106.95), (60.1, 107.95), (60.25, 108.0), (61.8, 107.9), (64.15, 108.05), (64.2, 108.1)]),
 ('AON_3V3', 8, 0.25, [(64.2, 108.1), (66.3, 112.9)]),
 ('AON_3V3', 8, 0.25, [(66.3, 112.9), (58.25, 118.2)]),
 ('AON_SS', 8, 0.2, [(59.6, 110.9), (59.1, 110.3), (56.15, 108.85), (55.6, 108.25)]),
 ('AON_RT', 8, 0.2, [(60.55, 111.75), (62.3, 113.35)]),
 ('AON_PGOOD', 8, 0.2, [(60.45, 107.35), (65.1, 107.5), (66.4, 108.1)]),
)
VIAS=(
('AON_IN', (58.8, 110.95)),
('AON_SS', (59.6, 110.9)),
('AON_RT', (60.55, 111.75)),
('AON_3V3', (58.7, 106.55)),
('AON_IN', (59.5, 106.6)),
('AON_PGOOD', (60.45, 107.35)),
('AON_GND', (59.0, 108.75)),
('AON_IN', (57.6, 105.85)),
('AON_IN', (62.0, 111.5)),
('AON_GND', (62.0, 108.55)),
('AON_GND', (65.95, 114.4)),
('AON_GND', (56.6, 108.35)),
('AON_GND', (63.7, 112.05)),
('AON_3V3', (58.25, 118.2)),
('AON_3V3', (66.3, 112.9)),
('AON_3V3', (64.2, 108.1)),
('AON_SS', (55.6, 108.25)),
('AON_RT', (62.3, 113.35)),
('AON_PGOOD', (66.4, 108.1)),
)
def paths(port):return ROUTES
def via_specs():return VIAS
def apply(board):
 port=pads(board);nets={}
 for net,keys in SCHEME.items():
  n=p.NETINFO_ITEM(board,net);board.Add(n);nets[net]=n
  for key in keys:
   assert not port[key].GetNetCode(),key
   port[key].SetNet(n)
 for net,layer,w,pts in paths(port):
  for a,b in zip(pts,pts[1:]):
   if a==b:continue
   t=p.PCB_TRACK(board);t.SetLayer(layer);t.SetNet(nets[net]);t.SetWidth(p.FromMM(w));t.SetStart(mm(a));t.SetEnd(mm(b));board.Add(t)
 for net,pos in via_specs():
  v=p.PCB_VIA(board);v.SetPosition(mm(pos));v.SetViaType(p.VIATYPE_THROUGH);v.SetWidth(p.FromMM(.55));v.SetDrill(p.FromMM(.3));v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNet(nets[net]);board.Add(v)
 z=p.ZONE(board);z.SetLayer(p.In1_Cu);z.SetNet(nets['AON_GND']);z.SetLocalClearance(p.FromMM(.5));z.SetMinThickness(p.FromMM(.2));z.SetPadConnection(p.ZONE_CONNECTION_FULL)
 a=z.Outline();a.NewOutline()
 for x,y in [(51.5,103),(67,103),(67,118.5),(51.5,118.5)]:a.Append(p.FromMM(x),p.FromMM(y))
 board.Add(z);board.BuildConnectivity();p.ZONE_FILLER(board).Fill(board.Zones())
def verify(board):
 port=pads(board); expected={key:net for net,keys in SCHEME.items() for key in keys}
 assert {key:z.GetNetname() for key,z in port.items() if z.GetNetname() in SCHEME}==expected
 def edge(net,layer,w,a,b):return net,layer,round(w*1_000_000),*sorted((a,b))
 wanted=Counter(edge(net,layer,w,a,b) for net,layer,w,pts in paths(port) for a,b in zip(pts,pts[1:]) if a!=b)
 got=Counter(edge(t.GetNetname(),t.GetLayer(),p.ToMM(t.GetWidth()),xy(t.GetStart()),xy(t.GetEnd())) for t in board.GetTracks() if not isinstance(t,p.PCB_VIA) and t.GetNetname() in SCHEME)
 assert got==wanted
 via=Counter((v.GetNetname(),xy(v.GetPosition())) for v in board.GetTracks() if isinstance(v,p.PCB_VIA) and v.GetNetname() in SCHEME)
 assert via==Counter(via_specs())
 assert all(v.GetWidth(p.F_Cu)==550000 and v.GetDrillValue()==300000 for v in board.GetTracks() if isinstance(v,p.PCB_VIA) and v.GetNetname() in SCHEME)
 z,=[q for q in board.Zones() if q.GetNetname()=='AON_GND']
 assert z.GetLayer()==p.In1_Cu and z.IsFilled()
 assert all(z.GetFilledPolysList(p.In1_Cu).Contains(mm(pt)) for net,pt in VIAS if net=='AON_GND')
 assert not port['D1','2'].GetNetCode() and not port['D2','2'].GetNetCode() and not port['U38','9'].GetNetCode()
 print('AON physical netlist / copper readback',sum(got.values()),sum(via.values()),'ground mm2',z.GetFilledArea()/1e12)
