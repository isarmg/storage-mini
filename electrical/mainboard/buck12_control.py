"""LM5149 local bias and boot routing. Does not install the power train."""
import math
import pcbnew as p

SCHEME={
    'BUCK12_BOOT': (('U9','15'),('C205','2')),
    'BUCK12_SW': (('U9','14'),('C205','1')),
    'BUCK12_VCC': (('U9','9'),('C204','2')),
    'BUCK12_VDDA': (('U9','8'),('C207','1'),('R203','2')),
    'BUCK12_FB': (('U9','6'),('R203','1')),
    'GND': (('U9','7'),('U9','10'),('U9','25'),('C204','1'),('C207','2')),
}
# Both ends of each 2-terminal capacitor are reached on front copper only.
# Do not fan out SW to the final switching power island before it is designed.
ROUTES=(
    ('BUCK12_BOOT',('U9','15'),('C205','2'),.22),
    ('BUCK12_SW',('U9','14'),('C205','1'),.22),
    ('BUCK12_VCC',('U9','9'),('C204','2'),.22),
    ('GND',('U9','10'),('C204','1'),.22),
)

def pads(board):
    return {(f.GetReference(),z.GetNumber()):z for f in board.GetFootprints() for z in f.Pads()
            if z.IsOnLayer(p.F_Cu) and z.GetNumber()}

def u_mm(q):
    return (p.ToMM(q.x),p.ToMM(q.y))

def apply(board):
    port=pads(board)
    assert all(key in port and not port[key].GetNetCode() for seq in SCHEME.values() for key in seq)
    nets={}
    for name,seq in SCHEME.items():
        n=p.NETINFO_ITEM(board,name)
        board.Add(n)
        nets[name]=n
        for key in seq:port[key].SetNet(n)
    def via_free_route(name,start,end,width):
        a,b=port[start].GetPosition(),port[end].GetPosition()
        x,y=u_mm(a); xx,yy=u_mm(b)
        direction=1 if xx>x else -1
        # Leave the pin straight; use an outside 45° transition; reach the MLCC's pad horizontally.
        p1=(x+direction*.44,y)
        p2=(p1[0]+direction*abs(yy-y),yy)
        assert (xx-p2[0])*direction>=.12,(name,a,b)
        nodes=[(x,y),p1,p2,(xx,yy)]
        for (x1,y1),(x2,y2) in zip(nodes,nodes[1:]):
            t=p.PCB_TRACK(board);t.SetLayer(p.F_Cu);t.SetNet(nets[name]);t.SetWidth(p.FromMM(width))
            t.SetStart(p.VECTOR2I(p.FromMM(x1),p.FromMM(y1)))
            t.SetEnd(p.VECTOR2I(p.FromMM(x2),p.FromMM(y2)))
            board.Add(t)
    for spec in ROUTES:via_free_route(*spec)

def verify(board):
    port=pads(board)
    expected={key:name for name,seq in SCHEME.items() for key in seq}
    actual={key:z.GetNetname() for key,z in port.items() if z.GetNetCode()}
    assert actual==expected,(actual,expected)
    tracks=list(board.GetTracks())
    assert len(tracks)==3*len(ROUTES) and all(not isinstance(t,p.PCB_VIA) and
        t.GetLayer()==p.F_Cu and abs(p.ToMM(t.GetWidth())-.22)<1e-8 for t in tracks)
    done={}
    for n,start,end,width in ROUTES:
        q=[t for t in tracks if t.GetNetname()==n]
        current=u_mm(port[start].GetPosition()); finish=u_mm(port[end].GetPosition())
        total=0.; counts=0
        while current!=finish:
            found=[t for t in q if u_mm(t.GetStart())==current]
            assert len(found)==1,(n,current)
            t=found[0];q.remove(t)
            there=u_mm(t.GetEnd());total+=math.dist(current,there);current=there;counts+=1
        assert counts==3 and not q and total<2.5,(n,total)
        done[n]=round(total,4)
    return done
