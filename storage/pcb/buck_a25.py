"""A25 local 3.3 V power stage, conservative DNP engineering candidate.
Texas Instruments SLVSD05H, RNN0018A 4222688/E. No power-up release.
"""
import pcbnew as p
import lands as L
import power_input as P
import route_a25 as router
VIN=P.OUT
OUT='M2_3V3_BUS'
SW='M2_BUCK_SW'
G='GND'

def lands():
    # Explicit pad dimensions are the TI drawing p37; separate paste windows.
    f=[]
    for n,x,y,w,h in [(1,-1.65,-.925,.6,.25),(2,-1.375,-.35,1.15,.4),
        (3,-1.375,.3,1.15,.25),(4,-1.375,.85,1.15,.25),(5,-1.375,1.4,1.15,.25),
        (6,-.3,.65,.3,2.6),(7,.3,.65,.3,2.6),
        (8,1.375,1.4,1.15,.25),(9,1.375,.85,1.15,.25),(10,1.375,.3,1.15,.25),
        (11,1.375,-.35,1.15,.4),(12,1.65,-.925,.6,.25)]+[(n,1.25-(n-13)*.5,-1.65,.25,.6) for n in range(13,19)]:
        f.append(P.rr(n,x,y,w,h,'"F.Cu" "F.Mask"'+(' "F.Paste"' if n not in (2,6,7,11) else '')))
        if n in (2,11):
            f.append(P.rr('',x,y,w,.36,'"F.Paste"'))
        if n in (6,7):
            for yy in (-.2825,.651,1.585):
                f.append(P.rr('',x,yy,.3,.733,'"F.Paste"'))
    L.save('TI_RNN0018A_TPS56C215',(0,0,3.6,3.6),f,[L.box(0,0,.5,3.6,3.6,1),L.box(-1.2,-1.2,1.01,.2,.2,.02,L.METAL)],'TI SLVSD05H p37 RNN0018A 4222688/E')
    L.save('MLCC_0805_VREG16V',(0,0,2.1,1.4),[L.smd(1,-.9,0,1.0,1.4),L.smd(2,.9,0,1.0,1.4)],
           [L.box(0,0,.7,2.1,1.4,1.4,(.6,.47,.29))],'Murata GRM21BR61C106KE15 body / IPC nominal review land')
    # Coilcraft doc 871-3: total copper span 4.72, gap1.78, pad height6.50.
    # High-dv/dt marked start lead assigned pad1, rotating to face the IC.
    L.save('Coilcraft_XAL7020_122',(0,0,8,8),[L.smd(1,-1.625,0,1.47,6.5),L.smd(2,1.625,0,1.47,6.5)],
        [L.box(0,0,1,8,8,2),L.box(-2.6,0,2.01,.15,3,.02,L.METAL)],'Coilcraft XAL7020-122 doc871-3 manufacturer land, 2mm max height')

def make(B):
    lands()
    def part(ref,fp,val,x,y,pins,angle=0):
        f=B.part(ref,fp,val,(x,y),angle,pins)
        f.SetAttributes(f.GetAttributes()|p.FP_DNP)
        return f
    def pad(f,n):
        q=f.FindPadByNumber(str(n)).GetPosition()
        return tuple(round(p.ToMM(v)-75,6) for v in q)
    def route(n,pts,w=.2,layer=p.F_Cu):
        for a,b in zip(pts,pts[1:]):
            if a!=b:B.track(n,a,b,w,layer)
    def via(n,xy):
        v=p.PCB_VIA(B.b);v.SetPosition(B.pt(*xy));v.SetWidth(p.FromMM(.55));v.SetDrill(p.FromMM(.3));v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNet(B.net(n));B.b.Add(v)
    pin={1:'M2_BUCK_BOOT',2:VIN,3:G,4:G,5:G,6:SW,7:SW,8:G,9:G,10:G,11:VIN,12:G,13:'M2_BUCK_FB',14:'M2_BUCK_SS',15:'M2_BUCK_EN',16:'M2_BUCK_PG',17:'M2_BUCK_VREG5',18:'M2_BUCK_MODE'}

    u=part('U1','TI_RNN0018A_TPS56C215','TPS56C215RNNR | DNP engineering',1,-44.3,{str(k):v for k,v in pin.items()},90)
    l=part('L1','Coilcraft_XAL7020_122','XAL7020-122MEC 1.2uH | DNP engineering',7.5,-44.3,{'1':SW,'2':OUT})
    def t(n,ps,w=.2,layer=p.F_Cu):route(n,ps,w,layer)
    def g(q,v,w=.25):t(G,[q,v],w);via(G,v)
    for k in (3,4,5,8,9,10):
        q=pad(u,k);g(q,(q[0],q[1]+(1 if k<=5 else -1)),.22)
    g(pad(u,12),(-.65,-46.85),.2)
    for k in (6,7):
        q=pad(u,k);t(SW,[q,(3.1,q[1]),(3.35,-44.3)],.28)
    t(SW,[(3.35,-44.3),pad(l,1)],1.25)
    # Bootstrap: capacitor a few mm from switch/BOOT; trace is separate from load copper.
    cb=part('C50',P.C,'100nF 16V X7R | DNP',-1,-40.2,{'1':pin[1],'2':SW},270)
    t(pin[1],[pad(u,1),(.075,-42.05),(-1,-41.0),pad(cb,1)],.2)
    v=(-1,-38.9);t(SW,[pad(cb,2),v]);via(SW,v)
    q=(3.7,-44.3);via(SW,q);sw_link=(v,q)
    # Two close 22uF local input capacitors; parallel additional bulk.
    inputs=[]
    for i,(x,y,rot) in enumerate([(.65,-49.3,90),(.65,-38.3,270),(-8,-49.3,90),(-8,-39.0,270),(-11,-49.3,90),(-11,-40.5,270)]):
        f=part('C'+str(51+i),P.C12,'GRM31C81E226KE11L 22uF 25V X6S | DNP DC bias qualification',x,y,{'1':VIN,'2':G},rot)
        inputs.append(f);q=pad(f,1);r=pad(f,2)
        vv=(q[0]+(.95 if x>0 else -.95),q[1]);t(VIN,[q,vv],.45);via(VIN,vv)
        g(r,(r[0]+(.95 if x>0 else -.95),r[1]),.45)
    for k,f in [(2,inputs[1]),(11,inputs[0])]:
        q=pad(u,k);r=pad(f,1)
        # keep left of same-row PGND escape and away from boot.
        if k==2:t(VIN,[q,(.65,-41.1),r],.35)
        else:t(VIN,[q,(.65,-47.35),r],.35)
    vi=[(pad(f,1)[0]+(.95 if i<2 else -.95),pad(f,1)[1]) for i,f in enumerate(inputs)]

    caps=[]
    for i,(x,y,rot) in enumerate([(14,-48.0,90),(19,-48,90),(24,-48,90),(14,-42.5,270),(19,-42.5,270),(24,-42.5,270)]):
        f=part('C'+str(57+i),P.C12,'GRM31CR61C476ME44L 47uF 16V X5R | DNP DC bias qualification',x,y,{'1':OUT,'2':G},rot)
        caps.append(f);q=pad(f,1);r=pad(f,2)
        g(r,(r[0]+.95,r[1]),.45)
        vv=(q[0]+.95,q[1]);t(OUT,[q,vv],.5);via(OUT,vv)
    t(OUT,[pad(l,2),(14,-44.3),(24,-44.3)],2.8)
    for x in (11.8,12.6,13.4,14.2,18.2,19.0,23.2,24.0):via(OUT,(x,-44.3))
    for f in caps:
        q=pad(f,1);t(OUT,[q,(q[0],-44.3)],.6)
    for a,b in zip(caps[:3],caps[1:3]):
        qa=pad(a,1);qb=pad(b,1);t(OUT,[(qa[0]+.95,qa[1]),(qb[0]+.95,qb[1])],1.0,p.In4_Cu)
    for a,b in zip(caps[3:],caps[4:]):
        qa=pad(a,1);qb=pad(b,1);t(OUT,[(qa[0]+.95,qa[1]),(qb[0]+.95,qb[1])],1.0,p.In4_Cu)
    # Converter's six pitch fanouts, orderly 0.8mm-spaced via row.
    esc={}
    for k in range(13,19):
        q=pad(u,k);v=(-2.8,-46.3+(k-13)*.8)
        t(pin[k],[q,(-1.3,q[1]),(-2.05,v[1]),v],.2);via(pin[k],v);esc[k]=v
    # Candidate support components: all top. Local ground and other signal
    # wiring complete in the following refinement.
    def c(ref,val,x,y,n):return part(ref,P.C,val+' | DNP',x,y,{'1':n,'2':G},180)
    def r(ref,val,x,y,n1,n2,rot=0):return part(ref,P.R,val+' | DNP',x,y,{'1':n1,'2':n2},rot)
    ctrls=[
        r('R50','45.3k 0.1%',-4.9,-46.8,OUT,pin[13]),
        r('R51','9.88k 0.1%',-4.9,-45.4,pin[13],G,180),
        r('C63','150pF C0G',-4.9,-48.2,OUT,pin[13]),
        c('C64','100nF X7R',-4.9,-44.0,pin[14]),
        r('R52','10k 1%',-4.9,-42.6,pin[15],G,180),
        r('R53','10k 1%',-4.9,-41.2,pin[16],pin[17],180),
        part('C65','MLCC_0805_VREG16V','GRM21BR61C106KE15L 10uF 16V X5R | DNP DC bias qualification',-4.9,-39.8,{'1':pin[17],'2':G}),
        r('R54','62k 1%',-4.9,-38.4,pin[17],pin[18]),
        r('R55','51k 1%',-4.9,-37.0,pin[18],G,180),
    ]
    f={k.GetReference():k for k in ctrls}
    # Local top copper common nodes, then via escape for each independently.
    t(pin[13],[pad(f['C63'],2),pad(f['R50'],2),pad(f['R51'],1)],.2)
    t(OUT,[pad(f['C63'],1),pad(f['R50'],1)],.2)
    vo=(-6.2,-48.2);t(OUT,[pad(f['C63'],1),vo],.2);via(OUT,vo)

    for ref,n,dx in [('R51',2,-.8),('C64',2,-.8),('R52',2,-.8),('C65',2,1.05),('R55',2,-.8)]:
        q=pad(f[ref],n);g(q,(q[0]+dx,q[1]),.2)
    t(pin[17],[pad(f['R53'],2),pad(f['C65'],1),pad(f['R54'],1)],.2)
    t(pin[18],[pad(f['R54'],2),pad(f['R55'],1)],.2)
    targets={13:('R50',2),14:('C64',1),15:('R52',1),16:('R53',1),17:('C65',1),18:('R54',2)}
    dest={}
    for k,(rff,n) in targets.items():
        q=pad(f[rff],n);v=(q[0]+(.75 if k!=17 else -.85),q[1])
        t(pin[k],[q,v],.2);via(pin[k],v)
        # Local signal plane B.Cu, fan out from chip.
        dest[k]=v
    router.connect(B,SW,*sw_link,.25,p.B_Cu,3)
    for k in range(13,19):
        router.connect(B,pin[k],esc[k],dest[k],.2,{13:p.B_Cu,14:p.In2_Cu,15:p.In3_Cu,16:p.In4_Cu,17:p.B_Cu,18:p.In2_Cu}[k],2.8)
    router.connect(B,OUT,vo,(14.95,-46.55),.2,p.In4_Cu,4)
    # Power connections are routed after all vias and controls exist.
    for a,b,w in [(vi[0],vi[2],.75),(vi[2],vi[4],.75),(vi[1],vi[3],.75),(vi[3],vi[5],.75),(vi[2],vi[3],.8),((-23,-39.6),vi[5],1.0)]:
        router.connect(B,VIN,a,b,w,p.In3_Cu,5)
    return u,l
