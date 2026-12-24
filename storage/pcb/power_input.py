"""M2 A3 independent, unpowered TPS259474L input protection island."""
import math
import pcbnew as p
import lands as L
U='TI_RPW0010A_TPS259474'
R='Passive_0402_nominal'; C='MLCC_0402_nominal'; C12='MLCC_1206_nominal'
PROBE='Probe_1500x2000'
VIN='M2_12V_RAW'; OUT='M2_12V_PROT'; EN='M2_12V_EN'; OV='M2_12V_OVLO'
PG='M2_12V_PG'; PGTH='M2_12V_PGTH'; ILM='M2_12V_ILM'; DVDT='M2_12V_DVDT'; GND='GND'
CENTER=(-29,-44.2)

def rounded_poly(poly,r=.05):
    a=sum(x*v-y*u for (x,y),(u,v) in zip(poly,poly[1:]+poly[:1]))
    if a<0: poly=poly[::-1]
    ret=[]
    for i,b in enumerate(poly):
        l=poly[i-1]; q=poly[(i+1)%len(poly)]
        u=(l[0]-b[0],l[1]-b[1]); v=(q[0]-b[0],q[1]-b[1])
        u=(u[0]/math.hypot(*u),u[1]/math.hypot(*u)); v=(v[0]/math.hypot(*v),v[1]/math.hypot(*v))
        if u[0]*v[1]-u[1]*v[0]>=0: ret.append(b); continue
        c=(b[0]+r*(u[0]+v[0]),b[1]+r*(u[1]+v[1]))
        pa=math.atan2(-v[1],-v[0]); pb=math.atan2(-u[1],-u[0])
        while pb<pa:pb+=2*math.pi
        for j in range(9):
            t=pa+(pb-pa)*j/8
            ret.append((c[0]+r*math.cos(t),c[1]+r*math.sin(t)))
    return ret

def custom(n,ax,ay,poly,layers):
    xy=' '.join(f'(xy {x-ax:.6f} {y-ay:.6f})' for x,y in rounded_poly(poly))
    return (f'(pad "{n}" smd custom (at {ax} {ay}) (size 0.1 0.1) (layers {layers}) '
            '(options (clearance outline) (anchor rect)) '
            f'(primitives (gr_poly (pts {xy}) (width 0) (fill yes))))')

def rr(n,x,y,w,h,layers,r=.05,mask=False):
    return (f'(pad "{n}" smd roundrect (at {x:g} {y:g}) (size {w:g} {h:g}) '
            f'(layers {layers}) (roundrect_rratio {r/min(w,h):.8f})'
            + (' (solder_mask_margin 0.025)' if mask else '') + ')')

def lands():
    # TI SLVSFC9C p73/74, drawing 4225183/A.
    copper='"F.Cu" "F.Mask"'; paste='"F.Paste"'
    pads=[]
    for sx,ns in [(-1,[1,2,3,4]),(1,[10,9,8,7])]:
        for sy,j in [(-1,0),(1,3)]:
            n=ns[j]
            cu=[(.6,.55),(1.2,.55),(1.2,.85),(.85,.85),(.85,1.2),(.6,1.2)]
            pa=[(.6,.55),(1.2,.55),(1.2,.825),(.825,.825),(.825,1.2),(.6,1.2)]
            pads.append(custom(n,sx*.9,sy*.7,[(sx*x,sy*y) for x,y in cu],copper))
            pads.append(custom('',sx*.9,sy*.6875,[(sx*x,sy*y) for x,y in pa],paste))
        for n,y in zip(ns[1:3],[-.225,.225]):
            pads.append(rr(n,sx*.9,y,.6,.25,copper,mask=True))
            pads.append(rr('',sx*.9,y,.6,.25,paste))
    for n,x in [(5,-.25),(6,.25)]:
        pads.append(rr(n,x,0,.3,2.4,copper,mask=True))
        for y in (-.63,.63):pads.append(rr('',x,y,.28,1.06,paste))
    L.save(U,(0,0,2,2),pads,[L.box(0,0,.5,2,2,1),L.box(-.65,-.65,1.02,.2,.2,.03,L.METAL)],
           'TI TPS259474LRPWR / RPW0010A copper & paste / 4225183/A')
    for name,bw,bh,h,px,pw,ph,col in [
        (R,1,.5,.4,.475,.55,.6,L.BLACK),
        (C,1,.5,.55,.475,.55,.6,(.6,.47,.29)),
        (C12,3.2,1.6,1.8,1.45,1.4,1.75,(.6,.47,.29))]:
        boxes=[L.box(0,0,h/2,bw,bh,h,col)]
        for s in (-1,1):boxes.append(L.box(s*bw*.4,0,h/2,bw*.2,bh,h,L.METAL))
        L.save(name,(0,0,bw,bh),[L.smd(i,s*px,0,pw,ph) for i,s in [(1,-1),(2,1)]],boxes,
               'Nominal IPC trial land; verify ordered part process')
    L.save(PROBE,(0,0,1.5,2.0),[L.smd(1,0,0,1.5,2,paste=False)],desc='Isolated coupon access only')

def make(B):
    lands()
    def xy(x,y): return CENTER[0]+x,CENTER[1]+y
    def add(ref,name,val,x,y,signals,back=False,angle=0):
        f=B.part(ref,name,val,xy(x,y),angle+(180 if back else 0),signals)
        return f
    def pad(f,n):
        q=f.FindPadByNumber(str(n)).GetPosition()
        return (round(p.ToMM(q.x)-75-CENTER[0],6),round(p.ToMM(q.y)-75-CENTER[1],6))
    def route(n,pts,w=.2,layer=p.F_Cu):
        for a,b in zip(pts,pts[1:]):
            if a!=b:B.track(n,xy(*a),xy(*b),w,layer)
    def via(n,pt):
        v=p.PCB_VIA(B.b);v.SetPosition(B.pt(*xy(*pt)));v.SetWidth(p.FromMM(.55));v.SetDrill(p.FromMM(.3));v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNet(B.net(n));B.b.Add(v)
    u=add('U3',U,'TPS259474LRPWR',0,0,{'1':EN,'2':OV,'3':PG,'4':PGTH,'5':VIN,'6':OUT,'7':DVDT,'8':GND,'9':ILM})
    # EN remains disconnected from J11/mainboard. Pull-down is the only connection.
    r=add('R31',R,'10k 1%',-7.5,-1.6,{ '1':EN,'2':GND},angle=180)
    route(EN,[pad(u,1),(-1.6,-.7),(-2.4,-1.6),pad(r,1)])
    route(GND,[pad(r,2),(-8.8,-1.6)]);via(GND,(-8.8,-1.6))
    # OV, PG and PGTH escape separately to the rear.
    for n,pn,pt in [(OV,2,(-2,-.225)),(PG,3,(-3.1,.8)),(PGTH,4,(-2,1.65))]:
        route(n,[pad(u,pn),(-1.45,pad(u,pn)[1]),pt]);via(n,pt)
    ovh=add('R32',R,'100k 1%',-11.5,-3.0,{'1':VIN,'2':OV},True)
    ovl=add('R33',R,'10k 1%',-11.5,-1.3,{'2':OV,'1':GND},True)
    pg=add('TP32',PROBE,'PG OPEN DRAIN',-7.2,1,{'1':PG},True)
    pgh=add('R34',R,'82k 1%',-4.5,2.65,{'1':OUT,'2':PGTH},True)
    pgl=add('R35',R,'10k 1%',-4.5,3.8,{'2':PGTH,'1':GND},True)
    route(OV,[(-2,-.225),(-4.475,-.225),pad(ovl,2),pad(ovh,2)],layer=p.B_Cu)
    route(GND,[pad(ovl,1),(-11.025,-.35)]);via(GND,(-11.025,-.35))
    route(PG,[(-3.1,.8),pad(pg,1)],layer=p.B_Cu)
    route(PGTH,[(-2,1.65),(-4.975,1.65),pad(pgh,2),pad(pgl,2)],layer=p.B_Cu)
    via(GND,(-3,3.8))
    # Top-side 12V input access and capacitor from the upper central power land.
    cin=add('C31',C12,'GRM31CR71H475KA12L 4.7uF 50V',.0,-3.2,{'1':VIN,'2':GND})
    raw=add('TP33',PROBE,'RAW 12V PROBE',-6.5,-3.15,{'1':VIN})
    route(VIN,[(-.25,-1.15),(-.25,-2.1)],.28)
    route(VIN,[(-.25,-2.1),pad(cin,1)],.65)
    route(VIN,[pad(cin,1),(-5.2,-3.2),pad(raw,1)],.65)
    for pt in [(2.5,-3.2),(1.45,-1.95)]:
        route(GND,[pad(cin,2),pt],.35);via(GND,pt)
    via(VIN,(-.25,-2.1));route(VIN,[(-.25,-2.1),(-2,-2.1),pad(ovh,1)],.2,p.B_Cu)
    # OUT escapes below; a rear divider is powered from its own protected-output net.
    cout=add('C32',C12,'GRM31CR71H475KA12L 4.7uF 50V',1.5,3.2,{'1':OUT,'2':GND})
    out=add('TP34',PROBE,'PROTECTED 12V PROBE',6,3.2,{'1':OUT},True)
    route(OUT,[(.25,1.15),(.25,1.9)],.28)
    route(OUT,[(.25,1.9),pad(cout,1)],.65)
    via(OUT,(.25,1.9))
    route(OUT,[(.25,1.9),(.25,4.5),(6,4.5),pad(out,1)],.65,p.B_Cu)
    route(OUT,[(.25,1.9),(-1,2.65),pad(pgh,1)],.2,p.B_Cu)
    for pt in [(4,3.2),(4.3,2.3)]:
        route(GND,[pad(cout,2),pt],.35);via(GND,pt)
    # Pin7 slew control, pin8 reference, pin9 750ohm current threshold.
    cd=add('C33',C,'6.8nF 25V X7R',3.2,1.4,{'1':DVDT,'2':GND})
    ri=add('R36',R,'750R 1%',3.2,-1.2,{'1':ILM,'2':GND})
    route(DVDT,[pad(u,7),(1.7,.7),(2.3,1.4),pad(cd,1)])
    route(ILM,[pad(u,9),(1.55,-.225),(2.3,-1.2),pad(ri,1)])
    for f,pt in [(cd,(4.4,1.4)),(ri,(4.4,-1.2))]:
        route(GND,[pad(f,2),pt]);via(GND,pt)
    route(GND,[pad(u,8),(2.25,.225)]);via(GND,(2.25,.225))

    # All six formerly backside parts now top-mounted at unchanged XY. The
    # old back traces retain functional topology but reach top pads through
    # short external escapes, not via-in-pad. Pad orientation mirrored by 180.
    for f in (ovh,ovl,pgh,pgl):
        for pin in ('1','2'):
            q=pad(f,pin);side=1 if q[0]>round(p.ToMM(f.GetPosition().x)-75-CENTER[0],6) else -1
            n=f.FindPadByNumber(pin).GetNetname()
            if f==ovl and n==GND:continue
            if f==pgl and n==GND:route(GND,[q,(-3,3.8)]);continue
            pt=(q[0]+side*.82,q[1])
            route(n,[q,pt]);via(n,pt);route(n,[q,pt],layer=p.B_Cu)
    for f,pin,dy in ((pg,'1',1.4),(out,'1',1.4)):
        q=pad(f,pin);pt=(q[0],q[1]+dy);n=f.FindPadByNumber(pin).GetNetname()
        route(n,[q,pt]);via(n,pt);route(n,[q,pt],layer=p.B_Cu)
