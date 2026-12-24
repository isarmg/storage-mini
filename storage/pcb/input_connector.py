"""J11 dedicated 12V source input. PCB-side only; harness and host-end not qualified."""
import pcbnew as p
import lands as L
NAME='Molex_2053380002_PicoLock2_2P'
RAW='M2_12V_RAW'; GND='GND'
SHIFT_X=-10;SHIFT_Y=9.8
POS=(-10+SHIFT_X,-55.25+SHIFT_Y)
def lands():
    # Molex 2053380000-SD rev B, sheet 2, top view; contact-row datum (0,0).
    # Circuit 1 right. Nail center uses 1.1/2 + 1.67 + 1.0 =3.22.
    pads=[L.smd(1,1,0,1.1,1.45),L.smd(2,-1,0,1.1,1.45)]
    pads += [L.smd('MP'+str(i),s*3.22,-5.975,1.35,2.9) for i,s in enumerate((-1,1),1)]
    # Planar conservative male body+nails envelope A+2*0.4 =8.75, depth7.6, height2.6.
    # Diagram's mating side negative Y; rear plane 0.075 above terminal datum.
    models=[L.box(0,-1.55,1.3,7.95,3.25,2.6)]
    for s in (-1,1):
        models.append(L.box(s*3.4,-5.35,1.3,1.15,4.35,2.6))
        models.append(L.box(s*4.175,-5.975,.075,.4,2.6,.15,L.METAL))
        models.append(L.box(s*1,-2.4,.95,.55,3.0,.3,L.GOLD))
    models.append(L.box(1,-.4,2.62,.6,.6,.025,L.METAL))
    L.save(NAME,(0,-3.725,8.75,7.6),pads,models,
           'Molex 2053380000-SD rev B sheet2 exact 2-circuit contact and nail land; envelope model')
def make(B):
    lands()
    f=B.part('J11',NAME,'2053380002 / 12V INPUT',POS,-90,{'1':RAW,'2':GND})
    def xy(a):return tuple(round(p.ToMM(v)-75,6) for v in a)
    def pad(n):
        x,y=xy(f.FindPadByNumber(str(n)).GetPosition());return x-SHIFT_X,y-SHIFT_Y
    def moved(q):return q[0]+SHIFT_X,q[1]+SHIFT_Y
    assert pad(1)==(-10,-54.25) and pad(2)==(-10,-56.25)
    def route(n,points,w,layer):
        for a,b in zip(points,points[1:]):B.track(n,moved(a),moved(b),w,layer)
    def via(n,pt):
        v=p.PCB_VIA(B.b);v.SetPosition(B.pt(*moved(pt)));v.SetWidth(p.FromMM(.55));v.SetDrill(p.FromMM(.3));v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNet(B.net(n));B.b.Add(v)
    for n,pin,y in [(RAW,1,-54.25),(GND,2,-56.25)]:
        pts=[pad(pin),(-11.3,y),(-12.1,y)]
        route(n,pts,.9,p.F_Cu)
        for q in pts[1:]:via(n,q)
    # Wide dedicated In2 path avoids existing through holes; no new signal routes.
    route(RAW,[(-19.25,-56.1),(-18.5,-54.4),(-17.15,-54.8625),(-16.3,-55.18),
               (-15.8,-54.2),(-13,-54.2),(-12.1,-54.25),(-11.3,-54.25)],1.0,p.In2_Cu)
    # One additional raw-side via joins C31 input rather than relying on A3 single via alone.
    via(RAW,(-20.7,-55.9))
    route(RAW,[(-20.7,-55.9),(-19.25,-56.1)],.8,p.In2_Cu)
    route(RAW,[(-20.7,-55.9),(-20.45,-57.2)],.5,p.F_Cu)
    B.label('1+',-11.4+SHIFT_X,-53.0+SHIFT_Y,.8,layer=p.F_SilkS)
    B.label('2-',-11.4+SHIFT_X,-57.65+SHIFT_Y,.8,layer=p.F_SilkS)
    return f
