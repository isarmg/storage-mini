"""AON supervisor, Schmitt conditioner and arm latch; output isolated from CE/power stages."""
import pcbnew as p
import json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent
SCHEME={
'AON_3V3':(('U41','1'),('U41','2'),('U43','2'),('U43','7'),('U43','8'),('U55','5'),('C400','2'),('C402','1'),('C453','1'),('R313','1')),
'AON_GND':(('U41','5'),('U41','7'),('U43','4'),('U55','2'),('C400','1'),('C402','2'),('C453','2'),('R312','2'),('R454','2')),
'AON_PGOOD':(('U41','4'),),
'AON_RESET_RAW':(('U41','6'),('R313','2'),('U55','1')),
'AON_RESET_N':(('U55','6'),('U43','6')),
'AON_ARM_REQ':(('R312','1'),('U55','3')),
'AON_ARM_CLK':(('U55','4'),('U43','1')),
'AON_ARMED':(('U43','5'),('R454','1')),
}
def pads(board):
 return {(f.GetReference(),z.GetNumber()):z for f in board.GetFootprints() for z in f.Pads() if z.GetNumber()}
def xy(v):return tuple(round(p.ToMM(x),6) for x in v)
def mm(q):return p.VECTOR2I(round(q[0]*1e6),round(q[1]*1e6))
def assign(board):
 port=pads(board); nets={}
 for net,keys in SCHEME.items():
  n=board.FindNet(net)
  if n is None:
   n=p.NETINFO_ITEM(board,net);board.Add(n)
  nets[net]=n
  for key in keys:
   assert not port[key].GetNetCode(),key
   port[key].SetNet(n)
 return nets
def routes():
 return json.loads((ROOT/'latch-routes.json').read_text())
def apply(board):
 nets=assign(board)
 for net,layer,w,pts in routes()['routes']:
  for a,b in zip(pts,pts[1:]):
   if a==b:continue
   t=p.PCB_TRACK(board);t.SetLayer(layer);t.SetNet(nets[net]);t.SetWidth(p.FromMM(w));t.SetStart(mm(a));t.SetEnd(mm(b));board.Add(t)
 for net,pos in routes()['vias']:
  v=p.PCB_VIA(board);v.SetPosition(mm(pos));v.SetViaType(p.VIATYPE_THROUGH);v.SetWidth(p.FromMM(.55));v.SetDrill(p.FromMM(.30));v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNet(nets[net]);board.Add(v)
 board.BuildConnectivity();p.ZONE_FILLER(board).Fill(board.Zones())
def verify(board):
 port=pads(board)
 expected={key:net for net,keys in SCHEME.items() for key in keys}
 assert all(port[k].GetNetname()==n for k,n in expected.items())
 assert not port['U41','3'].GetNetCode() and not port['U43','3'].GetNetCode()
 # CE uses a separate, unconnected permission net: the ARM output still cannot release a charger.
 assert port['U5','7'].GetNetname()=='CHG_CE_N'
 assert port['Q42','1'].GetNetname()=='CHG_CE_REQ'
 assert not any(port[k].GetNetname()=='CHG_CE_REQ' for k in expected)
 # Original AON has its own verified copper. Separately compare every added route signature.
 def tr(net,layer,w,a,b):
  return net,layer,round(w*1e6),*sorted((tuple(a),tuple(b)))
 want=Counter(tr(n,l,w,a,b) for n,l,w,pts in routes()['routes'] for a,b in zip(pts,pts[1:]) if a!=b)
 got=Counter(tr(t.GetNetname(),t.GetLayer(),p.ToMM(t.GetWidth()),xy(t.GetStart()),xy(t.GetEnd())) for t in board.GetTracks() if not isinstance(t,p.PCB_VIA))
 assert all(got[k]>=v for k,v in want.items())
 vv=Counter((v.GetNetname(),xy(v.GetPosition())) for v in board.GetTracks() if isinstance(v,p.PCB_VIA))
 assert all(vv[n,tuple(pos)]==1 for n,pos in routes()['vias'])
 print('AON latch actual new tracks',sum(want.values()),'vias',len(routes()['vias']))
