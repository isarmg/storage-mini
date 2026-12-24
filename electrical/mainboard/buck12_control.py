"""SM128 LM5149 bias, fixed FB and localized ground. Not the power train."""
from collections import Counter
import math
import pcbnew as p

SCHEME = {
    'BUCK12_BOOT': (('U9','15'), ('C205','2')),
    'BUCK12_SW': (('U9','14'), ('C205','1')),
    'BUCK12_VCC': (('U9','9'), ('C204','2')),
    'BUCK12_VDDA': (('U9','8'), ('C207','1'), ('R203','2')),
    'BUCK12_RT': (('U9','4'), ('R217','2')),
    'BUCK12_VIN': (('U9','12'), ('C217','2'), ('C219','2')),
    'BUCK12_ISNS_FILTERED': (('U9','20'), ('C218','1'), ('R205','1')),
    'BUCK12_VOUT_FILTERED': (('U9','21'), ('C218','2'), ('R218','1')),
    'BUCK12_FB': (('U9','6'), ('R203','1')),
    'GND': (('U9','7'), ('U9','10'), ('U9','25'), ('C204','1'), ('C207','2'), ('R217','1'), ('C217','1'), ('C219','1')),
}
BIAS_VIAS = ((116.05,86.35),(118.0,87.53))
RT_GND_VIA = (117.4,84.6)
VIN_VIA = (121.25,90.4)
VIN_GND_VIA = (119.55,89.15)
ISNS_VIA = (124.55,86.45)
VOUT_VIA = (124.55,85.55)
THERMAL_VIAS = tuple((x,y) for x in (121.55,122.45) for y in (85.85,87.,88.15))
PLANE = ((115.5,84.15),(124.8,84.15),(124.8,89.6),(115.5,89.6))

def pads(board):
    return {(f.GetReference(),z.GetNumber()):z for f in board.GetFootprints() for z in f.Pads()
            if (z.IsOnLayer(p.F_Cu) or z.IsOnLayer(p.B_Cu)) and z.GetNumber()}

def u_mm(q):
    return (p.ToMM(q.x),p.ToMM(q.y))

def mm(q):
    return p.VECTOR2I(p.FromMM(q[0]),p.FromMM(q[1]))

def paths(port):
    def pad(r,n):
        return u_mm(port[(r,str(n))].GetPosition())
    def boot(n,target):
        a,b=pad('U9',n),pad('C205',target)
        x,y=a
        q=(x+.44,y)
        r=(q[0]+abs(b[1]-y),b[1])
        return [a,q,r,b]
    v1,v2=BIAS_VIAS
    # The two MLCC loops stay on F.Cu. The low-current VDDA strap to
    # R203 crosses the other routes on In2.Cu, shielded by In1.Cu GND.
    return (
        ('VIN_C219','BUCK12_VIN',p.B_Cu,.22,[pad('C217',2),pad('C219',2)]),
        ('VIN_C219_return','GND',p.B_Cu,.22,[pad('C217',1),pad('C219',1)]),
        ('VIN_top','BUCK12_VIN',p.F_Cu,.20,[pad('U9',12),VIN_VIA]),
        ('VIN_back','BUCK12_VIN',p.B_Cu,.20,[VIN_VIA,(121.25,90.775),pad('C217',2)]),
        ('VIN_return','GND',p.B_Cu,.20,[pad('C217',1),(119.55,90.625),VIN_GND_VIA]),
        ('ISNS_top','BUCK12_ISNS_FILTERED',p.F_Cu,.20,[pad('U9',20),(124.35,86.25),ISNS_VIA]),
        ('VOUT_top','BUCK12_VOUT_FILTERED',p.F_Cu,.20,[pad('U9',21),(124.35,85.75),VOUT_VIA]),
        ('ISNS_back','BUCK12_ISNS_FILTERED',p.B_Cu,.20,[ISNS_VIA,(125.52,86.45),pad('C218',1)]),
        ('VOUT_back','BUCK12_VOUT_FILTERED',p.B_Cu,.20,[VOUT_VIA,(125.52,85.55),pad('C218',2)]),
        ('ISNS_R','BUCK12_ISNS_FILTERED',p.B_Cu,.20,[pad('C218',1),(125.97,86.90),pad('R205',1)]),
        ('VOUT_R','BUCK12_VOUT_FILTERED',p.B_Cu,.20,[pad('C218',2),(125.97,85.10),pad('R218',1)]),
        ('BOOT','BUCK12_BOOT',p.F_Cu,.22,boot(15,2)),
        ('SW','BUCK12_SW',p.F_Cu,.22,boot(14,1)),
        ('RT','BUCK12_RT',p.F_Cu,.20,[pad('U9',4),(119.7,85.75),(119.7,84.85),pad('R217',2)]),
        ('RT_return','GND',p.F_Cu,.20,[pad('R217',1),(117.65,84.85),RT_GND_VIA]),
        ('VCC','BUCK12_VCC',p.F_Cu,.22,[pad('U9',9),(117.85,88.25),(116.825,87.225),pad('C204',2)]),
        ('PGND_return','GND',p.F_Cu,.22,[pad('U9',10),(116.825,88.75),pad('C204',1)]),
        ('VDDA','BUCK12_VDDA',p.F_Cu,.22,[pad('U9',8),(118.92,87.75),pad('C207',1)]),
        ('AGND_return','GND',p.F_Cu,.22,[pad('U9',7),(119.4,87.25),(118.72,86.57),pad('C207',2)]),
        ('FB','BUCK12_FB',p.F_Cu,.22,[pad('U9',6),(119.9,86.75),(118.95,85.8),pad('R203',1)]),
        ('AGND_DAP','GND',p.F_Cu,.22,[pad('U9',7),(121.2,87.25)]),
        ('PGND_DAP','GND',p.F_Cu,.22,[pad('U9',10),(121.2,88.75)]),
        ('bias_R203','BUCK12_VDDA',p.F_Cu,.20,[pad('R203',2),(116.05,86.24),v1]),
        ('bias_C207','BUCK12_VDDA',p.F_Cu,.20,[pad('C207',1),v2]),
        ('bias_inner','BUCK12_VDDA',p.In2_Cu,.20,[v1,(117.12,86.35),v2]),
    )

def apply(board):
    port=pads(board)
    assert all(key in port and not port[key].GetNetCode() for seq in SCHEME.values() for key in seq)
    nets={}
    for name,seq in SCHEME.items():
        n=p.NETINFO_ITEM(board,name)
        board.Add(n)
        nets[name]=n
        for key in seq:
            port[key].SetNet(n)
    for _,net,layer,width,pts in paths(port):
        for a,b in zip(pts,pts[1:]):
            t=p.PCB_TRACK(board)
            t.SetLayer(layer); t.SetNet(nets[net]); t.SetWidth(p.FromMM(width))
            t.SetStart(mm(a)); t.SetEnd(mm(b)); board.Add(t)
    for net,positions in [('BUCK12_VDDA',BIAS_VIAS),('BUCK12_VIN',(VIN_VIA,)),('BUCK12_ISNS_FILTERED',(ISNS_VIA,)),('BUCK12_VOUT_FILTERED',(VOUT_VIA,)),('GND',THERMAL_VIAS+(RT_GND_VIA,VIN_GND_VIA,))]:
        for xy in positions:
            v=p.PCB_VIA(board)
            v.SetPosition(mm(xy)); v.SetViaType(p.VIATYPE_THROUGH)
            v.SetWidth(p.FromMM(.6)); v.SetDrill(p.FromMM(.3))
            v.SetLayerPair(p.F_Cu,p.B_Cu); v.SetNet(nets[net]); board.Add(v)
    # Via-in-pad thermal locations require filled/capped qualified fabrication.
    # This is a local reference region, not a released full-board ground stack.
    zone=p.ZONE(board)
    zone.SetLayer(p.In1_Cu); zone.SetNet(nets['GND'])
    zone.SetLocalClearance(p.FromMM(.25)); zone.SetMinThickness(p.FromMM(.2))
    zone.SetPadConnection(p.ZONE_CONNECTION_FULL)
    outline=zone.Outline(); outline.NewOutline()
    for x,y in PLANE:
        outline.Append(p.FromMM(x),p.FromMM(y))
    board.Add(zone)
    board.BuildConnectivity()
    p.ZONE_FILLER(board).Fill(board.Zones())

def verify(board):
    port=pads(board)
    expected={key:name for name,seq in SCHEME.items() for key in seq}
    from bulk12_a28 import INPUT,OUTPUT
    bulk=set(INPUT)|set(OUTPUT)|{'QB1','QB2','L5','C503'}
    actual={key:z.GetNetname() for key,z in port.items() if key[0] not in bulk and z.GetNetname() in SCHEME and (z.GetNetname()!='GND' or key[0] in {k[0] for k in expected})}
    # A27 grounds U9 PFM/SYNC and unused VCCX; old pins remain exact.
    if actual.get(('U9','16'))=='GND' and actual.get(('U9','18'))=='GND':
        expected.update({('U9','16'):'GND',('U9','18'):'GND'})
    # A31 is the only additional authorized load on the existing VIN branch.
    if ('F2','1') in port:
        assert port[('F2','2')].GetNetname()=='CLK5V_FUSED_IN'
        expected[('F2','1')]='BUCK12_VIN'
    a32=('R547','1') in port
    if a32:
        expected.update({('U9','1'):'GND',('U9','24'):'GND',('R548','1'):'BUCK12_VDDA'})
        assert port[('R548','2')].GetNetname()=='BUCK12_PGOOD_LOCAL'
    assert actual==expected,(actual,expected)
    def q(xy):
        pt=mm(xy)
        return (pt.x,pt.y)
    def edge(net,layer,width,a,b):
        return (net,layer,p.FromMM(width),*sorted((q(a),q(b))))
    wanted=Counter(edge(net,layer,width,a,b) for _,net,layer,width,pts in paths(port)
        for a,b in zip(pts,pts[1:]))
    traces=[t for t in board.GetTracks() if not isinstance(t,p.PCB_VIA) and t.GetNetname() in SCHEME]
    got=Counter(edge(t.GetNetname(),t.GetLayer(),p.ToMM(t.GetWidth()),u_mm(t.GetStart()),u_mm(t.GetEnd())) for t in traces)
    assert not (wanted-got) and all(k[0] in (('GND','BUCK12_VIN','BUCK12_SW','BUCK12_VDDA') if a32 else ('GND','BUCK12_VIN','BUCK12_SW')) for k in got-wanted),(got-wanted,wanted-got)
    traces=[t for t in traces if edge(t.GetNetname(),t.GetLayer(),p.ToMM(t.GetWidth()),u_mm(t.GetStart()),u_mm(t.GetEnd())) in wanted]
    vias=[t for t in board.GetTracks() if isinstance(t,p.PCB_VIA) and t.GetNetname() in SCHEME]
    expected_vias=Counter([('BUCK12_VDDA',v) for v in BIAS_VIAS]+[('BUCK12_VIN',VIN_VIA),('BUCK12_ISNS_FILTERED',ISNS_VIA),('BUCK12_VOUT_FILTERED',VOUT_VIA)]+[('GND',v) for v in THERMAL_VIAS+(RT_GND_VIA,VIN_GND_VIA,)])
    actual_vias=Counter((v.GetNetname(),u_mm(v.GetPosition())) for v in vias)
    assert not(expected_vias-actual_vias) and all(k[0] in ('GND','BUCK12_VIN','BUCK12_SW') for k in actual_vias-expected_vias)
    vias=[v for v in vias if (v.GetNetname(),u_mm(v.GetPosition())) in expected_vias]
    assert all(v.GetWidth(p.F_Cu)==p.FromMM(.6) and v.GetDrillValue()==p.FromMM(.3) and
        v.GetViaType()==p.VIATYPE_THROUGH for v in vias)
    ep=port[('U9','25')].GetBoundingBox()
    assert all(ep.Contains(mm(v)) for v in THERMAL_VIAS+((121.2,87.25),(121.2,88.75)))
    zone,=[z for z in board.Zones() if z.GetNetname()=='GND' and z.GetLayer()==p.In1_Cu and z.GetFilledPolysList(p.In1_Cu).Contains(mm(THERMAL_VIAS[0]))]
    assert zone.GetLayer()==p.In1_Cu and zone.GetNetname()=='GND' and zone.IsFilled()
    filled=zone.GetFilledPolysList(p.In1_Cu)
    assert filled.OutlineCount()==1
    assert all(filled.Contains(mm(v)) for v in THERMAL_VIAS+(RT_GND_VIA,VIN_GND_VIA,))
    assert all(not filled.Contains(mm(v)) for v in BIAS_VIAS+(ISNS_VIA,VOUT_VIA))
    area=zone.GetFilledArea()/p.FromMM(1)**2
    if a32:
        ext,=[z for z in board.Zones() if z.GetLayer()==p.In1_Cu and z.GetNetname()=='GND' and u_mm(z.GetPosition())==(115.5,81.0)]
        assert ext.GetAssignedPriority()==1 and ext.GetFilledPolysList(p.In1_Cu).OutlineCount()==1
        extended=ext.GetFilledArea()/p.FromMM(1)**2
        # New short HDI control escapes consume measured area in original return, compensated by the connected added return plane.
        assert 41.5<area<43 and 29.5<extended<31 and area+extended>71
    else:assert 45<area<51,area
    return {**{k:round(sum(math.dist(a,b) for a,b in zip(pts,pts[1:])),4)
        for k,_,_,_,pts in paths(port)},'traces':len(traces),'vias':len(vias),'In1_ground_mm2':round(area,4)}
