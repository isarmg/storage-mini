"""CE local sink and DNP signal-ground reference only; no permission or source-power release."""
from collections import Counter
import json
from pathlib import Path
import pcbnew as p
ROOT=Path(__file__).resolve().parent
SCHEME={
 'AON_3V3':(('R310','1'),),
 'CHG_CE_N':(('U5','7'),('R310','2'),('Q42','3')),
 'CHG_CE_REQ':(('Q42','1'),('R311','1')),
 'CHG_PGND':(('Q42','2'),('R311','2'),('R455','1')),
 'AON_GND':(('R455','2'),),
}
def pads(board):return {(f.GetReference(),z.GetNumber()):z for f in board.GetFootprints() for z in f.Pads() if z.GetNumber()}
def mm(q):return p.VECTOR2I(round(q[0]*1e6),round(q[1]*1e6))
def xy(q):return tuple(round(p.ToMM(v),6) for v in q)
def routes():return json.loads((ROOT/'ce-routes.json').read_text())
def apply(board):
    port=pads(board);nets={}
    for net,keys in SCHEME.items():
        n=board.FindNet(net)
        if n is None:n=p.NETINFO_ITEM(board,net);board.Add(n)
        nets[net]=n
        for k in keys:
            assert not port[k].GetNetCode(),k
            port[k].SetNet(n)
    for net,layer,w,pts in routes()['routes']:
        for a,b in zip(pts,pts[1:]):
            if a==b:continue
            t=p.PCB_TRACK(board);t.SetLayer(layer);t.SetNet(nets[net]);t.SetWidth(p.FromMM(w));t.SetStart(mm(a));t.SetEnd(mm(b));board.Add(t)
    for net,pos in routes()['vias']:
        v=p.PCB_VIA(board);v.SetPosition(mm(pos));v.SetViaType(p.VIATYPE_THROUGH);v.SetWidth(p.FromMM(.55));v.SetDrill(p.FromMM(.30));v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNet(nets[net]);board.Add(v)
    board.BuildConnectivity();p.ZONE_FILLER(board).Fill(board.Zones())
def route_edges(net_filter=lambda n:True):
    return Counter((n,l,round(w*1e6),*sorted((tuple(a),tuple(b)))) for n,l,w,pts in routes()['routes'] if net_filter(n) for a,b in zip(pts,pts[1:]) if a!=b)
def verify(board):
    port=pads(board)
    assert all(port[k].GetNetname()==n for n,keys in SCHEME.items() for k in keys)
    assert {k for k,z in port.items() if z.GetNetname()=='CHG_CE_REQ'}==set(SCHEME['CHG_CE_REQ'])
    assert {k for k,z in port.items() if z.GetNetname()=='CHG_CE_N'}==set(SCHEME['CHG_CE_N'])
    assert next(f for f in board.GetFootprints() if f.GetReference()=='R455').GetAttributes()&p.FP_DNP
    wanted=route_edges()
    actual=Counter((t.GetNetname(),t.GetLayer(),t.GetWidth(),*sorted((xy(t.GetStart()),xy(t.GetEnd())))) for t in board.GetTracks() if not isinstance(t,p.PCB_VIA))
    assert all(actual[k]>=v for k,v in wanted.items())
    vv=Counter((v.GetNetname(),xy(v.GetPosition()),v.GetWidth(p.F_Cu),v.GetDrillValue()) for v in board.GetTracks() if isinstance(v,p.PCB_VIA))
    assert all(vv[n,tuple(q),550000,300000]==1 for n,q in routes()['vias'])
    print('CE local physical circuit:',sum(wanted.values()),'segments,',len(routes()['vias']),'vias; permission unconnected')
