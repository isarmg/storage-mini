"""Run with KiCad 10's Python. Regenerates both boards, replacing manual edits."""
import json
from pathlib import Path
from math import sqrt
import pcbnew as p
import lands as L
import e1s_layout as E
import power_input as P
import sys

HERE = Path(__file__).resolve().parent
G = json.loads((HERE/'../../mechanical/geometry.json').read_text())
MM = p.FromMM


def pt(x, y):
    return p.VECTOR2I(round((x+75)*1e6), round((y+75)*1e6))


def local(x, y, angle):
    # Board frame is x right / y down. Positive rotation is counterclockwise.
    return (lambda u,v:(x+v,y-u)) if angle == 90 else (lambda u,v:(x+u,y+v))


def net(name):
    if name not in nets:
        nets[name] = p.NETINFO_ITEM(b,name)
        b.Add(nets[name])
    return nets[name]


def part(ref, name, value, xy, angle=0, signals=None):
    f = p.FootprintLoad(str(L.LIB),name)
    if not f:
        raise IOError(name)
    f.SetFPID(p.LIB_ID("SM128_Drive",name))
    f.SetReference(ref)
    f.SetValue(value)
    f.SetPosition(pt(*xy))
    b.Add(f)
    f.SetOrientationDegrees(angle)
    f.Value().SetVisible(False)
    f.Reference().SetVisible(False)
    for a in f.Pads():
        key = a.GetNumber()
        if key in (signals or {}):
            a.SetNet(net(signals[key]))
    return f


def line(a, c, layer=p.Edge_Cuts, mid=None):
    s = p.PCB_SHAPE(b)
    s.SetLayer(layer)
    s.SetWidth(MM(.05 if layer==p.Edge_Cuts else .13))
    if mid is None:
        s.SetShape(p.SHAPE_T_SEGMENT)
        s.SetStart(pt(*a))
        s.SetEnd(pt(*c))
    else:
        s.SetShape(p.SHAPE_T_ARC)
        s.SetArcGeometry(pt(*a), pt(*mid), pt(*c))
    b.Add(s)


def path(points, layer=p.Edge_Cuts):
    for a,c in zip(points,points[1:]):
        line(a,c,layer)


def label(msg,x,y,h=.9,layer=p.F_SilkS,angle=0):
    t = p.PCB_TEXT(b)
    t.SetLayer(layer)
    t.SetText(msg)
    t.SetTextSize(p.VECTOR2I(MM(h),MM(h)))
    t.SetTextThickness(MM(min(.23,h*.16)))
    t.SetPosition(pt(x,y))
    t.SetTextAngle(p.EDA_ANGLE(angle,p.DEGREES_T))
    if layer==p.B_SilkS: t.SetMirrored(True)
    b.Add(t)


def track(name, a, c, w=.25, side=p.F_Cu):
    t = p.PCB_TRACK(b)
    t.SetStart(pt(*a))
    t.SetEnd(pt(*c))
    t.SetWidth(MM(w))
    t.SetLayer(side)
    t.SetNet(net(name))
    b.Add(t)


def via(xy):
    v = p.PCB_VIA(b)
    v.SetPosition(pt(*xy))
    v.SetWidth(MM(.6))
    v.SetDrill(MM(.3))
    v.SetLayerPair(p.F_Cu,p.B_Cu)
    v.SetNet(net('GND'))
    b.Add(v)


def block(ref, kind, x, y, value):
    part(ref, 'TBD_'+kind, value+' | TBD NO PADS', (x,y))
    label(ref+' '+kind if kind!='SW' else ref, x, y, .8)


def service(m):
    y = -54.0 if m else -55.5
    if m:
        f=part('J10',L.DATA80,'DF40TC(2.0)-80DS candidate | DNP position IDs',(-44,-52.55))
        f.SetAttributes(f.GetAttributes() | p.FP_DNP)
    else:
        block('J10','BTB',-23,y,'PCIe / sideband flex')
    block('J11','12V',-3,y,'Dedicated protected input')
    block('U2','CLK',26,y,'Local clock fanout')
    block('R1','ID',32,y,'Passive board ID')
    if m:
        block('U1','BUCK',7,y,'TPS546B24A candidate')
        block('L1','IND',16,y,'Buck inductor')
        for i,x in enumerate([-25,-16,-7,2,11],1):
            block(f'U{10+i}','SW',x,55.4,f'S{i} TPS25947 family candidate')
        label('SM128   /   M.2   5X',-16,57.9,.9,layer=p.B_SilkS)
        label('REV A4    NO FAB',20,57.9,.85,layer=p.B_SilkS)
    else:
        block('U1','AUX',7,y,'3V3aux source')
        for i,x in enumerate([13,17,21],1):
            block(f'U{10+i}','SW',x,y,f'S{i} 12V protection')
        label('SM128    /    E1.S   3X',-21,-51.8,.82)
        label('A1    NO FAB',7,-51.8,.82)
    label('J10 DATA',-44 if m else -23,-52.55 if m else -59.7,.8,layer=p.B_SilkS if m else p.F_SilkS)
    label('12V IN',-3,-57.9 if m else -59.3,.8,layer=p.B_SilkS if m else p.F_SilkS)


def m2_window(t):
    # Profile of the mid-mount pocket. Opposed 60/120-degree R0.5 arcs
    # lead into the 21.30 opening. Extend through the SSD hot area.
    line(t(-10.65,1.8),t(10.65,1.8))
    for s in (-1,1):
        a = 2.3 + sqrt(3)/4
        d = a + sqrt(3)/4
        line(t(s*10.65,1.8),t(s*10.9,a),mid=t(s*11.15,2.3))
        line(t(s*10.9,a),t(s*10.65,d),mid=t(s*(11.15-sqrt(3)/4),d-.25))
        line(t(s*10.65,d),t(s*10.65,78.75))
        line(t(s*10.65,78.75),t(s*9.65,79.75),mid=t(s*(9.65+sqrt(.5)),78.75+sqrt(.5)))
    line(t(-9.65,79.75),t(9.65,79.75))


def drive(t, start, end, width, text, angle):
    a = width/2
    path([t(-a,start),t(a,start),t(a,end),t(-a,end),t(-a,start)],p.Dwgs_User)
    label(text,*t(0,(start+end)/2),1.5,p.Dwgs_User,angle-90)


def m2():
    # Reserve Y±58.8 mm straight edges for the two copper bridge corridors;
    # keep X sides and socket/window geometry unchanged. Top-facing flex escape TBD.
    right = [(42,-58.8),(49,-58),(55,-54.5),(58.5,-49),(60.5,-42),
             (60.5,42),(58.5,49),(55,54.5),(49,58),(46.6,58.8)]
    # A4: one continuous rear edge at Y=58.8; USB-C is on the lower mainboard.
    # Meet the existing corner chamfers at X=±46.6 without changing the rail corridor.
    left = [(-46.6,58.8),(-49,58),(-55,54.5),
            (-58.5,49),(-60.5,42),(-60.5,-42),(-58.5,-49),(-55,-54.5),
            (-51,-56.833333)]
    # A2 front-left FPC exit, original A1 rail span x=-35..35 unchanged.
    # Interior corners R0.5; existing five sockets/copper unchanged.
    path(right+left)
    line(left[-1],(-51,-55.7))
    line((-51,-55.7),(-50.5,-55.2),mid=(-50.5-.5*sqrt(.5),-55.7+.5*sqrt(.5)))
    line((-50.5,-55.2),(-37,-55.2))
    line((-37,-55.2),(-36.5,-55.7),mid=(-37+.5*sqrt(.5),-55.7+.5*sqrt(.5)))
    path([(-36.5,-55.7),(-36.5,-58.8),right[0]])
    for i,g in enumerate(G['m2'],1):
        x,y = g['center']
        rot = 90 if g['size'][0]>g['size'][1] else 0
        xy = (-54.5,y) if rot else (x,-45)
        t = local(*xy,rot)
        m2_window(t)
        power = f'S{i}_3V3'
        pins = {str(j):'GND' for j in L.M2_GND}
        pins.update({str(j):power for j in L.M2_PWR})
        pins.update({str(j):f'S{i}_{name}' for j,name in
                     [(41,'PER0_N'),(43,'PER0_P'),(47,'PET0_N'),(49,'PET0_P'),
                      (50,'PERST#'),(52,'CLKREQ#'),(53,'REFCLK_N'),(55,'REFCLK_P'),(54,'PEWAKE#')]})
        part(f'J{i}',L.M2,'10181068-002RLF',xy,rot,pins)
        part(f'H{i}','Anchor_2280','2280 RETENTION TBD',t(0,84.5),signals={'1':'GND'})
        drive(t,4.5,84.5,22,f'J{i}   /   M.2  2280    +    S{i}   /   3V3',rot)
        for j in L.M2_GND:
            u = L.pin_x(j)
            track('GND',t(u,.35),t(u,-.85),.2)
            if j in (3,71,75):
                track('GND',t(u,-.85),t(L.pin_x(1 if j==3 else 73),-.85),.2)
            else:
                via(t(u,-.85))
        # A local power comb on the rear of each socket. No bridge between slots.
        for j in L.M2_PWR:
            u = L.pin_x(j)
            track(power,t(u,-2.05),t(u,-3.45),.28)
        track(power,t(-9,-3.45),t(9,-3.45),.7)
        part(f'TP{i}','Probe_1mm',power,t(0,-4.65),signals={'1':power})
        track(power,t(0,-3.45),t(0,-4.65),.6)
        label(f'J{i}   M.2    /    3V3',*t(-12.5 if rot else 12.4,40),.9,angle=rot-90)
        label('1',*t(10,-3.75),.8,angle=rot-90)
    service(True)
    P.make(sys.modules[__name__])


def e1s_outline():
    edge = E.right_edge(G['inner_planes'])
    start = E.GH_X[0], -49.9
    path(edge+[(-39,-60.5),(-39,-50.6),(49,-50.6),start])
    prev = start
    for i,(gh,y) in enumerate(E.SOCKETS):
        for lower,(dy,w) in enumerate([(-14.08,1.60),(13.93,1.09)]):
            c = y+dy
            a,d = c-w/2,c+w/2
            # Opposing tangent R0.5 arcs at both roots of each sensing finger.
            k = sqrt(3)/4
            end = (gh+.5,a)
            if i and not lower:
                assert abs(prev[1]-(a-.5))<1e-6
                line(prev,(gh+.5-k,a-.25),mid=(prev[0]+.25,a-k))
                line((gh+.5-k,a-.25),end,mid=(gh+.25,a-.5+k))
            else:
                line(prev,(gh,a-.5))
                line((gh,a-.5),end,mid=(gh+.5-sqrt(.125),a-.5+sqrt(.125)))
            line(end,(gh+5,a))
            line((gh+5,a),(gh+5,d),mid=(gh+5+w/2,c))
            line((gh+5,d),(gh+.5,d))
            if lower and i<2:
                root = gh+.5-2*k
                line((gh+.5,d),(gh+.5-k,d+.25),mid=(gh+.25,d+.5-k))
                line((gh+.5-k,d+.25),(root,d+.5),mid=(root+.25,d+k))
                top,bot = y+E.ARM_TOP,y+E.ARM_BOTTOM
                r = (bot-top)/2
                line((root,top),(E.TIP+r,top))
                line((E.TIP+r,top),(E.TIP+r,bot),mid=(E.TIP,top+r))
                prev = (E.GH_X[i+1]+.5-2*k,bot)
                line((E.TIP+r,bot),prev)
            else:
                line((gh+.5,d),(gh,d+.5),mid=(gh+.5-sqrt(.125),d+.5-sqrt(.125)))
                prev = (gh,d+.5)
    path([prev,(gh,50.5),edge[0]])


def sense(i,gh,y,power):
    # A voltage probe spur only. No disk current runs through a finger.
    cy = y+(E.ARM_TOP+E.ARM_BOTTOM)/2
    lead = [(gh+6.1,y+6),(gh+6.62,y+6.52),
            (gh+6.62,cy-.8),(gh+5.82,cy),(49.5,cy)]
    for a,d in zip(lead,lead[1:]):
        track(power,a,d,.22)
    part(f'TP{10+i}','Sense_05',power,(49.5,cy),signals={'1':power})
    part(f'TP{20+i}','Sense_05','GND',(47.5,cy),signals={'1':'GND'})
    track('GND',(47.5,cy),(48.25,cy),.22)
    via((48.25,cy))


def e1s():
    e1s_outline()
    for i,(gh,y) in enumerate(E.SOCKETS,1):
        t = local(gh,y,90)
        power = f'S{i}_12V'
        pins = {f'B{k}':power for k in range(1,7)}
        pins.update({f'A{k}':'GND' for k in range(1,7)})
        pins.update({row+str(k):'GND' for row in 'AB' for k in range(13,29,3)})
        for row,idx,names in [('A',7,['SCL','SDA','SMRST#','LED','CLKREQ#','PRSNT#']),
                              ('B',10,['PERST#','3V3AUX','PWRDIS']),
                              ('B',14,['REFCLK_N','REFCLK_P']),
                              ('B',17,['PET0_N','PET0_P']),('A',17,['PER0_N','PER0_P'])]:
            pins.update({row+str(idx+k):f'S{i}_{name}' for k,name in enumerate(names)})
        part(f'J{i}',L.E1,'ME1005613401311',(gh,y),90,pins)
        perimeter = E.body(gh,y)
        path(perimeter+[perimeter[0]],p.Dwgs_User)
        label(f'J{i}    /    E1.S    +    S{i}   12V',-7,y-E.OFFSET,1.5,p.Dwgs_User)
        if i<3:
            sense(i,gh,y,power)
        for j in range(1,7):
            u = (j-14.5)*.6
            track(power,t(u,2.21),t(u,4),.32)
            track('GND',t(u,2.21),t(u,4),.32,p.B_Cu)
        track(power,t(-8.1,4),t(-5.1,4),.75)
        track('GND',t(-8.1,4),t(-5.1,4),.75,p.B_Cu)
        for u in (-8.1,-6.9,-5.1):
            track('GND',t(u,4),t(u,5.15),.3,p.B_Cu)
            via(t(u,5.15))
        track(power,t(-6,4),t(-6,6.1),.42)
        part(f'TP{i}','Probe_1mm',power,t(-6,6.1),signals={'1':power})
        for j in range(13,29,3):
            u = (j-14.5)*.6
            for side in (p.F_Cu,p.B_Cu):
                track('GND',t(u,2.21),t(u,3.9),.24,side)
            via(t(u,3.9))
        label(f'J{i}   1C',*t(2.3,5.85),.9,angle=90)
        label('B1',*t(-9.7,5.25),.8,angle=90)
    service(False)


def generate(only=None):
    global b,nets
    if only is None:
        L.generate()
    if only == 'M2':
        L.data80()
    if only != 'M2':
        L.save('Sense_05',(0,0,.5,.5),[L.smd(1,0,0,.5,.5,paste=False)])
    for code,thick,layout in [('M2',.8,m2),('E1S',1.93,e1s)]:
        if only and only!=code:
            continue
        rev = 'A4' if code == 'M2' else 'A1'
        b = p.BOARD()
        nets = {}
        b.SetCopperLayerCount(6)
        b.GetDesignSettings().SetBoardThickness(MM(thick))
        layout()
        label(f'SM128    /    {code}    +    {rev}     |     PLACEMENT ONLY     -     DO NOT FABRICATE',
              0,-67,1.45,p.Dwgs_User)
        if code=='E1S':
            label('9 mm connector   /   6 mm bay     +     check drive overhang',0,56,1.3,p.Dwgs_User)
        z = p.ZONE(b)
        z.SetLayer(p.In1_Cu)
        z.SetNet(net('GND'))
        z.SetLocalClearance(MM(.25))
        z.SetMinThickness(MM(.2))
        z.SetPadConnection(p.ZONE_CONNECTION_FULL)
        z.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS)
        poly = p.SHAPE_LINE_CHAIN()
        for x,y in [(-62,-62),(62,-62),(62,62),(-62,62)]:
            poly.Append(pt(x,y))
        poly.SetClosed(True)
        z.AddPolygon(poly)
        if code == 'M2':
            # Give the plane extra clearance at the R0.5 reliefs and the thermal windows.
            for i in range(1,6):
                f = b.FindFootprintByReference(f'J{i}')
                pos = f.GetPosition()
                t = local(p.ToMM(pos.x)-75,p.ToMM(pos.y)-75,f.GetOrientationDegrees())
                loop = p.SHAPE_LINE_CHAIN()
                for u,v in [(-11.85,1.1),(-11.85,4),(-11.35,5),(-11.35,80.5),
                            (11.35,80.5),(11.35,5),(11.85,4),(11.85,1.1)]:
                    loop.Append(pt(*t(u,v)))
                loop.SetClosed(True)
                z.Outline().AddHole(loop)
        b.Add(z)
        b.BuildConnectivity()
        p.ZONE_FILLER(b).Fill(b.Zones())
        name = HERE/f'SM128-{code}.kicad_pcb'
        p.SaveBoard(str(name),b)
        print(name)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only',choices=['M2','E1S'])
    generate(parser.parse_args().only)
