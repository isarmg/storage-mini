"""Independent per-drive 3.3 V fault-isolating latch-off eFuses.
TI TPS259474LRPWR, manufacturer RPW0010A, schematic/PCB electrical candidate.
PG/PGTH intentionally unconnected pending full supervisory bus; ITIMER
left open for minimum circuit-breaker blanking as in SLVSFC9C §7.3.5.2.
"""
import pcbnew as p
import power_input as P
import buck_a25 as BK
import route_a25 as router
G='GND'
BUS=BK.OUT
def prepare(B):
    links=[]
    for i,(cx,cy) in enumerate([(-45,-39.5),(-17,-38.1),(30.5,-38.2),(44,-39.5)],1):
        k=f'S{i}';out=k+'_3V3';en=k+'_EN';ov=k+'_OVLO';dv=k+'_DVDT';ilm=k+'_ILM'
        def xy(q):return (round(cx+q[0],6),round(cy+q[1],6))
        def part(ref,fp,val,x,y,pins,a=0):
            f=B.part(ref,fp,val+' | DNP',xy((x,y)),a,{str(k):v for k,v in pins.items()})
            f.SetAttributes(f.GetAttributes()|p.FP_DNP);return f
        def pad(f,n):
            x,y=f.FindPadByNumber(str(n)).GetPosition()
            return round(p.ToMM(x)-75-cx,6),round(p.ToMM(y)-75-cy,6)
        def route(n,pts,w=.2,layer=p.F_Cu):
            for a,b in zip(pts,pts[1:]):
                if a!=b:B.track(n,xy(a),xy(b),w,layer)
        def via(n,z):
            v=p.PCB_VIA(B.b);v.SetPosition(B.pt(*xy(z)));v.SetWidth(p.FromMM(.55));v.SetDrill(p.FromMM(.3));v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNet(B.net(n));B.b.Add(v)
        def esc(n,a,b,w=.2):route(n,[a,b],w);via(n,b);return xy(b)
        def r(j,val,x,y,n1,n2,a=0):return part(f'R{70+i*10+j}',P.R,val,x,y,{1:n1,2:n2},a)
        def c(j,val,x,y,n1,n2=G,a=0):return part(f'C{70+i*10+j}',P.C,val,x,y,{1:n1,2:n2},a)
        u=part(f'U{10+i}',P.U,'TPS259474LRPWR',0,0,{1:en,2:ov,5:BUS,6:out,7:dv,8:G,9:ilm})
        cin=c(0,'1uF 10V X5R',0,-2.25,BUS,G)
        cout=c(1,'1uF 10V X5R',0,2.25,out,G,180)
        route(BUS,[(-.25,-1.15),(-.25,-1.75),pad(cin,1)],.28)
        route(out,[(.25,1.15),(.25,1.75),pad(cout,1)],.28)
        iv=esc(BUS,pad(cin,1),(-1.45,-2.25),.35)
        ovv=esc(out,pad(cout,1),(1.45,2.25),.35)
        esc(BUS,(-1.45,-2.25),(-1.45,-3.05),.4)
        esc(out,(1.45,2.25),(1.45,3.05),.4)
        esc(G,pad(cin,2),(1.45,-2.25));esc(G,pad(cout,2),(-1.45,2.25))
        cr=c(2,'6.8nF 25V X7R',3,1.15,dv)
        ri=r(0,'1.24k 1%',3,-.9,ilm,G)
        route(dv,[pad(u,7),(1.6,.7),pad(cr,1)])
        route(ilm,[pad(u,9),(1.55,-.225),(1.95,-.9),pad(ri,1)])
        esc(G,pad(cr,2),(3.475,2.1));esc(G,pad(ri,2),(4.25,-.9))
        esc(G,pad(u,8),(2.15,.225))
        er=r(1,'10k 1%',-3.25,-1.5,en,G,180)
        rh=r(2,'19.1k 0.1%',-3.25,-.15,BUS,ov)
        rl=r(3,'10k 0.1%',-3.25,1.2,ov,G,180)
        route(en,[pad(u,1),(-1.5,-.7),pad(er,1)])
        esc(G,pad(er,2),(-4.5,-1.5))
        route(ov,[pad(u,2),(-1.55,-.225),pad(rh,2),pad(rl,1)])
        rhi=esc(BUS,pad(rh,1),(-4.5,-.15))
        esc(G,pad(rl,2),(-4.5,1.2))
        links.append((i,iv,ovv,rhi))
    return links

def finish(B,links):
    for i,iv,ovv,rhi in links:
        router.connect(B,BUS,iv,rhi,.25,p.In3_Cu,3)
        router.connect(B,BUS,(14.95,-46.55),iv,.8,p.In4_Cu,5)
        tx=[-36.75,-12.25,12.25,36.75][i-1]
        router.connect(B,f'S{i}_3V3',ovv,(tx,-35.65),.8,p.In3_Cu,5)
        # Parallel conductors lower branch voltage drop in this engineering design.
        router.connect(B,f'S{i}_3V3',(ovv[0],ovv[1]+.8),(tx,-35.65),1.0,p.B_Cu,5)
        # Existing power-pin escape corridor is only 0.35mm wide at the
        # GND via row. Duplicate exact geometry on B rather than forcing
        # wider trace through that corridor.
        pts=[(tx,-35.65),(tx+1,-34.65),(tx+1,-27.2),(tx,-26.6)]
        for aa,bb in zip(pts,pts[1:]):
            for layer in (p.B_Cu,p.In3_Cu):B.track(f'S{i}_3V3',aa,bb,.35,layer)
    # Wide 3.3 V distribution copper in front electronics band only.
    # Not underneath the M.2 card bodies; continuous reference GND remains In1.
    z=p.ZONE(B.b);z.SetLayer(p.In4_Cu);z.SetNet(B.net(BUS))
    z.SetLocalClearance(p.FromMM(.25));z.SetMinThickness(p.FromMM(.2))
    z.SetPadConnection(p.ZONE_CONNECTION_FULL)
    z.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS)
    poly=p.SHAPE_LINE_CHAIN()
    for x,y in [(-49.4,-51),(49.4,-51),(49.4,-34),(-49.4,-34)]:poly.Append(B.pt(x,y))
    poly.SetClosed(True);z.AddPolygon(poly);B.b.Add(z)
    # Second plane on B.Cu within electronics strip, with notch excluding
    # switch-node/inductor field area. Back remains component-free.
    z=p.ZONE(B.b);z.SetLayer(p.B_Cu);z.SetNet(B.net(BUS))
    z.SetLocalClearance(p.FromMM(.25));z.SetMinThickness(p.FromMM(.2))
    z.SetPadConnection(p.ZONE_CONNECTION_FULL);z.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS)
    poly=p.SHAPE_LINE_CHAIN()
    for x,y in [(-49.4,-51),(49.4,-51),(49.4,-34),(12,-34),(12,-49),(-8,-49),(-8,-34),(-49.4,-34)]:poly.Append(B.pt(x,y))
    poly.SetClosed(True);z.AddPolygon(poly);B.b.Add(z)
