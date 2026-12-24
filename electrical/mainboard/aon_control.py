"""Physical local LM5165Y always-on converter; upstream protective inputs and downstream load unassigned."""
import pcbnew as p
from collections import Counter
SCHEME={
 'AON_IN':(('D1','1'),('D2','1'),('U38','2'),('U38','7'),('C450','1')),
 'AON_GND':(('U38','10'),('U38','11'),('C450','2'),('C451','2'),('C452','2'),('R451','2'),('R453','2')),
 'AON_ILIM':(('U38','3'),('R453','1')),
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
 ('AON_SW',0,.20,[(58,109.70),(57.6,110.4),(57.6,110.90),(58.15,111.55),(59.25,111.95)]),
 ('AON_COUT_ESR',0,.20,[(65.49,112.9),(63.75,114.6)]),
 ('AON_IN',0,.30,[(57.6,104.50),(61.35,104.45)]),
 ('AON_GND',0,.20,[(58,106.90),(58.1,107.45),(59,108.30)]),
 ('AON_IN',0,.20,[(58.5,109.70),(58.35,110.40)]),
 ('AON_ILIM',0,.20,[(59,109.70),(59,110.45),(59.15,110.85)]),
 ('AON_SS',0,.20,[(59.5,109.70),(59.5,110.30),(60,110.8)]),
 ('AON_RT',0,.20,[(60,109.70),(60.2,110.05),(60.75,110.5)]),
 ('AON_3V3',0,.20,[(59,106.90),(58.9,106.35),(58.7,106.10)]),
 ('AON_IN',0,.20,[(59.5,106.90),(59.5,106.15)]),
 ('AON_PGOOD',0,.20,[(60,106.90),(60.45,106.90)]),
 ('AON_IN',0,.25,[(57.6,104.50),(57.6,105.85)]),
 ('AON_IN',0,.25,[(62.3,110.225),(62.1,110.8)]),
 ('AON_GND',0,.20,[(62.3,107.275),(62,108.55)]),
 ('AON_GND',0,.20,[(65.65,114.60),(66.2,114.60)]),
 ('AON_GND',0,.20,[(56.58,109),(56.6,108.35)]),
 ('AON_GND',0,.20,[(64.41,112.7),(64.4,112.05)]),
 ('AON_3V3',0,.20,[(59.25,117.35),(58.25,118.2)]),
 ('AON_3V3',0,.20,[(66.51,112.9),(66.6,113.7)]),
 ('AON_3V3',0,.20,[(64.79,108.1),(64.2,108.1)]),
 ('AON_SS',0,.20,[(55.62,109),(55.6,108.25)]),
 ('AON_RT',0,.20,[(63.39,112.7),(63.4,113.3)]),
 ('AON_PGOOD',0,.20,[(65.81,108.1),(66.4,108.1)]),
 ('AON_ILIM',0,.20,[(53.49,107.65),(52.85,107.65)]),
 ('AON_GND',0,.20,[(54.51,107.65),(54.8,107.0)]),
 ('AON_IN',6,.25,[(58.35,110.4),(58.4,109.7),(58.65,109.4),(60.6,109.4),(61.2,109.4),(61.6,110.6),(62.1,110.8)]),
 ('AON_IN',6,.25,[(58.65,109.4),(59.65,108.95),(59.5,106.15)]),
 ('AON_IN',6,.25,[(59.5,106.15),(59.35,105.2),(57.6,105.85)]),
 ('AON_3V3',8,.25,[(58.7,106.10),(58.9,106.95),(60.1,107.95),(60.25,108.0),(61.8,107.9),(64.15,108.05),(64.2,108.1)]),
 ('AON_3V3',8,.25,[(64.2,108.1),(66.6,113.7)]),
 ('AON_3V3',8,.25,[(66.6,113.7),(58.25,118.2)]),
 ('AON_SS',8,.20,[(60,110.8),(60,110.25),(59.8,109.45),(59.2,109.05),(57.3,109.15),(56.15,108.85),(55.6,108.25)]),
 ('AON_RT',8,.20,[(60.75,110.5),(61.1,112.0),(63.4,113.3)]),
 ('AON_PGOOD',8,.20,[(60.45,106.9),(65.1,107.5),(66.4,108.1)]),
 ('AON_ILIM',10,.20,[(59.15,110.85),(59.15,111.35),(56.7,111.35),(53.7,108.0),(52.85,107.65)]),
)
VIAS=(
('AON_IN',(58.35,110.4)),
('AON_ILIM',(59.15,110.85)),
('AON_SS',(60,110.8)),
('AON_RT',(60.75,110.5)),
('AON_3V3',(58.7,106.1)),
('AON_IN',(59.5,106.15)),
('AON_PGOOD',(60.45,106.9)),
('AON_GND',(59,108.3)),
('AON_IN',(57.6,105.85)),
('AON_IN',(62.1,110.8)),
('AON_GND',(62,108.55)),
('AON_GND',(66.2,114.6)),
('AON_GND',(56.6,108.35)),
('AON_GND',(64.4,112.05)),
('AON_3V3',(58.25,118.2)),
('AON_3V3',(66.6,113.7)),
('AON_3V3',(64.2,108.1)),
('AON_SS',(55.6,108.25)),
('AON_RT',(63.4,113.3)),
('AON_PGOOD',(66.4,108.1)),
('AON_ILIM',(52.85,107.65)),
('AON_GND',(54.8,107.0)),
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
 from interlock_latch import SCHEME as LATCH_SCHEME,routes as latch_routes
 from ce_control import SCHEME as CE_SCHEME,routes as ce_routes
 additional={key:net for net,keys in LATCH_SCHEME.items() if net in SCHEME for key in keys}
 additional.update({key:net for net,keys in CE_SCHEME.items() if net in SCHEME for key in keys})
 assert not set(expected)&set(additional)
 assert {key:z.GetNetname() for key,z in port.items() if z.GetNetname() in SCHEME}==expected|additional
 def edge(net,layer,w,a,b):return net,layer,round(w*1_000_000),*sorted((a,b))
 wanted=Counter(edge(net,layer,w,a,b) for net,layer,w,pts in paths(port) for a,b in zip(pts,pts[1:]) if a!=b)
 got=Counter(edge(t.GetNetname(),t.GetLayer(),p.ToMM(t.GetWidth()),xy(t.GetStart()),xy(t.GetEnd())) for t in board.GetTracks() if not isinstance(t,p.PCB_VIA) and t.GetNetname() in SCHEME)
 extra=Counter(edge(net,layer,w,tuple(a),tuple(b)) for net,layer,w,pts in latch_routes()['routes'] if net in SCHEME for a,b in zip(pts,pts[1:]) if a!=b)
 extra+=Counter(edge(net,layer,w,tuple(a),tuple(b)) for net,layer,w,pts in ce_routes()['routes'] if net in SCHEME for a,b in zip(pts,pts[1:]) if a!=b)
 assert got==wanted+extra
 via=Counter((v.GetNetname(),xy(v.GetPosition())) for v in board.GetTracks() if isinstance(v,p.PCB_VIA) and v.GetNetname() in SCHEME)
 assert via==Counter(via_specs())+Counter((net,tuple(pos)) for net,pos in latch_routes()["vias"] if net in SCHEME)+Counter((net,tuple(pos)) for net,pos in ce_routes()['vias'] if net in SCHEME)
 assert all(v.GetWidth(p.F_Cu)==550000 and v.GetDrillValue()==300000 for v in board.GetTracks() if isinstance(v,p.PCB_VIA) and v.GetNetname() in SCHEME)
 z,=[q for q in board.Zones() if q.GetNetname()=='AON_GND']
 assert z.GetLayer()==p.In1_Cu and z.IsFilled()
 assert all(z.GetFilledPolysList(p.In1_Cu).Contains(mm(pt)) for net,pt in VIAS if net=='AON_GND')
 assert not port['D1','2'].GetNetCode() and not port['D2','2'].GetNetCode() and not port['U38','9'].GetNetCode()
 print('AON converter original physical netlist / copper readback',sum(wanted.values()),len(via_specs()),'ground mm2',z.GetFilledArea()/1e12)
