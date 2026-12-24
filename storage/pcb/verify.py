"""Read back the saved KiCad geometry, connectivity and candidate fit. No write to PCB."""
import json
from itertools import combinations
from pathlib import Path
import pcbnew as p
import e1s_layout as E

HERE = Path(__file__).resolve().parent
G = json.loads((HERE/'../../mechanical/geometry.json').read_text())
SYS = json.loads((HERE/'../../design.json').read_text())
HOST = json.loads((HERE/'../../electrical/mainboard/placement.json').read_text())


def pos(q):
    return (round(p.ToMM(q.x)-75,6), round(p.ToMM(q.y)-75,6))


def clearance(loop):
    return round(-max(a*x+b*y+c for a,b,c in G['inner_planes'] for x,y in loop),4)


def points(contour):
    return [pos(contour.CPoint(k)) for k in range(contour.PointCount())]


def corners(x,y,w,h):
    return [(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)]


def check(code):
    m = code=='M2'
    b = p.LoadBoard(str(HERE/f'SM128-{code}.kicad_pcb'))
    poly = p.SHAPE_POLY_SET()
    assert b.GetBoardPolygonOutlines(poly,False) and poly.OutlineCount()==1
    assert poly.HoleCount(0)==0
    outline = points(poly.COutline(0))
    windows = [points(poly.CHole(0,i)) for i in range(poly.HoleCount(0))]
    assert clearance(outline)>0
    thickness = p.ToMM(b.GetDesignSettings().GetBoardThickness())
    assert thickness == (.8 if m else 1.93) and b.GetCopperLayerCount()==6
    assert any(z.IsFilled() and z.GetLayer()==p.In1_Cu and z.GetNetname()=='GND' for z in b.Zones())
    fp = {f.GetReference(): f for f in b.GetFootprints()}
    assert len(fp)==len(list(b.GetFootprints()))
    for f in fp.values():
        for pad in f.Pads():
            assert poly.Contains(pad.GetPosition()), (f.GetReference(),pad.GetNumber())
    if m:
        assert all(f.GetLayer()==p.F_Cu for f in fp.values())
        assert all(not a.IsOnLayer(p.B_Cu) or a.GetAttribute()!=p.PAD_ATTRIB_SMD for f in fp.values() for a in f.Pads())
    slots = []
    for i,g in enumerate(G[code.lower()],1):
        f = fp[f'J{i}']
        x,y = pos(f.GetPosition())
        deg = f.GetOrientationDegrees()
        assert deg == (0 if m else 90)
        if m:
            assert (x,y)==(g['center'][0],-27.45)
        else:
            assert (x,y)==E.SOCKETS[i-1]
        contacts = {a.GetNumber():a for a in f.Pads() if a.GetNumber()}
        pegs = sorted(p.ToMM(a.GetDrillSize().x) for a in f.Pads() if not a.GetNumber())
        assert pegs == ([1.15,1.65] if m else [2.4,2.4])
        if m:
            assert set(contacts)=={str(n) for n in range(1,76) if not 59<=n<=66}|{'MP1','MP2'}
            for k in range(1,76):
                if 59<=k<=66:
                    continue
                a = contacts[str(k)]
                assert a.IsOnLayer(p.F_Cu)
                u,v = -9.25+(k-1)*.25, -5.275 if k%2 else 2.275
                assert pos(a.GetPosition()) == ((x+v,y-u) if deg else (x+u,y+v))
            assert f'H{i}' not in fp
            assert not poly.Contains(p.VECTOR2I(p.FromMM(75+x),p.FromMM(75+y+84.5)))
            rect = (x+38.25,y,80,22) if deg else (x,y+38.25,22,80)
            supply = [str(j) for j in (2,4,12,14,16,18,70,72,74)]
            assert clearance(corners(*rect))>0
            # The opening passes through the body centre.
            assert not poly.Contains(p.VECTOR2I(*[p.FromMM(75+v) for v in rect[:2]]))
        else:
            assert len(contacts)==56
            for side,layer in [('A',p.B_Cu),('B',p.F_Cu)]:
                for n in range(1,29):
                    a = contacts[side+str(n)]
                    assert a.IsOnLayer(layer) and not a.IsOnLayer(p.F_Cu if side=='A' else p.B_Cu)
                    assert pos(a.GetPosition())==(round(x+2.21,6),round(y+8.1-.6*(n-1),6))
            assert contacts['B11'].GetNetname()==f'S{i}_3V3AUX'
            rect = (round(x-2.99-111.49/2,5),round(y-4.435,4),111.49,31.5)
            assert rect[1]==E.DRIVE_Y[i-1]
            # B1 location derived independently from the card's bottom edge.
            assert abs(pos(contacts['B1'].GetPosition())[1]-(rect[1]+15.75-3.215))<1e-5
            assert clearance(corners(x-1.32,y,15.2,29.32)) > 0
            assert clearance(E.body(x,y))==clearance(corners(*rect))
            supply = [f'B{n}' for n in range(1,7)]
        rail = f'S{i}_'+('3V3' if m else '12V')
        assert all(contacts[n].GetNetname()==rail for n in supply)
        assert fp[f'TP{i}'].FindPadByNumber('1').GetNetname()==rail
        slots.append(dict(ref=f'J{i}',datum=[x,y],body=rect,
                          body_clearance_mm=clearance(corners(*rect))))
    for a,d in combinations(slots,2):
        x,y,w,h = a['body']
        u,v,s,t = d['body']
        assert abs(x-u)>(w+s)/2 or abs(y-v)>(h+t)/2
    if m:
        j11=fp['J11'];assert j11.GetLayer()==p.F_Cu and j11.GetPadCount()==4
        assert {j11.FindPadByNumber(i).GetNetname() for i in ('MP1','MP2')}=={''}
        assert pos(j11.FindPadByNumber('1').GetPosition())==(-20,-44.45)
        assert pos(j11.FindPadByNumber('2').GetPosition())==(-20,-46.45)
        assert j11.FindPadByNumber('1').GetNetname()=='M2_12V_RAW'
        assert j11.FindPadByNumber('2').GetNetname()=='GND'
    else:
        assert not fp['J11'].GetPadCount()
    if m:
        for ref,cx in [('J10',-SYS['shared_mainboard']['storage_data_btb_center_pitch_mm']),('J12',0),('J13',SYS['shared_mainboard']['storage_data_btb_center_pitch_mm'])]:
            datum=fp[ref]; assert datum.GetPadCount()==120 and datum.GetAttributes() & p.FP_DNP
            assert pos(datum.GetPosition())==(cx,-55.5)
            assert all(not a.GetNetname() and not a.IsOnLayer(p.F_Paste) for a in datum.Pads())
            for row,y in [(1,1.54),(2,-1.54)]:
                for i in range(60):
                    a=datum.FindPadByNumber(str(2*i+row))
                    assert pos(a.GetPosition())==(round(cx-11.8+.4*i,6),round(-55.5+y,6))
                    assert tuple(p.ToMM(x) for x in (a.GetSize().x,a.GetSize().y))==(.2,.7)
    else:
        assert not fp['J10'].GetPadCount()
    # Reject accidental high-speed copper before a host pinout is defined.
    tracks = list(b.GetTracks())
    assert all(t.GetNetname() in {'GND'} | {f"S{i}_"+('3V3' if m else '12V')
               for i in range(1,len(slots)+1)} | ({'M2_12V_RAW','M2_12V_PROT','M2_12V_EN','M2_12V_OVLO','M2_12V_PG','M2_12V_PGTH','M2_12V_ILM','M2_12V_DVDT'} if m else set()) | ({'M2_3V3_BUS','M2_BUCK_SW','M2_BUCK_BOOT','M2_BUCK_FB','M2_BUCK_SS','M2_BUCK_EN','M2_BUCK_PG','M2_BUCK_VREG5','M2_BUCK_MODE'} | {f'S{i}_{k}' for i in range(1,5) for k in ('EN','OVLO','DVDT','ILM')} if m else set()) for t in tracks)
    vias = sum(t.Type()==p.PCB_VIA_T for t in tracks)
    report = dict(thickness_mm=thickness,substrate_clearance_mm=clearance(outline),
                  footprints=len(fp),pads_including_holes=sum(f.GetPadCount() for f in fp.values()),
                  segments=len(tracks)-vias,vias=vias,windows=0,FPC_through_slots=0,open_ended_reliefs=0,bridge_through_holes=0,slots=slots)
    if not m:
        report['nominal_connector_excess_mm']=9-SYS['alternative_drive_boards']['e1s']['nominal_drive_bay_mm']
        report['nominal_drive_left_mm']=[round(a['body'][0]-111.49/2,3) for a in slots]
        report['connector_clearance_mm']=[clearance(corners(x-1.32,y,15.2,29.32))
                                          for x,y in (a['datum'] for a in slots)]
        def inside(x,y):
            return poly.Contains(p.VECTOR2I(round((x+75)*1e6),round((y+75)*1e6)))
        for i,(a,d) in enumerate(zip(slots,slots[1:]),1):
            assert d['body'][1]-a['body'][1]==32
            # Read back the finger at both test points and at the neck.
            cy = pos(fp[f'TP{10+i}'].GetPosition())[1]
            assert fp[f'TP{10+i}'].FindPadByNumber('1').GetNetname()==f'S{i}_12V'
            assert fp[f'TP{20+i}'].FindPadByNumber('1').GetNetname()=='GND'
            for x in (47.5,49.5,51.5):
                for s in (-1,1):
                    assert inside(x,cy+s*.82) and not inside(x,cy+s*.83)
            assert not inside(E.TIP-.01,cy) and inside(E.TIP+.01,cy)
            assert E.TIP - max(a['datum'][0],d['datum'][0])+8.99 > .7
            assert min(cy-a['datum'][1],d['datum'][1]-cy)-.8225-14.66 > .3
        for a in slots:
            gh,cy = a['datum']
            # Confirm both castellated slots and the narrowest remaining strip.
            for offset,r in [(-14.08,.8),(13.93,.545)]:
                assert not inside(gh+5+r-.04,cy+offset)
                assert inside(gh+5+r+.85,cy+offset)
        usb = [q for q in HOST['components'] if q['ref'] in ('J3','J4')]
        assert len(usb)==2
        report['usb_y_gap_mm']=[round(q['y']-q['d']/2-slots[-1]['body'][1]-15.75,3) for q in usb]
        assert min(report['usb_y_gap_mm'])>=3
        assert slots[1]['body_clearance_mm']>1
        assert min(a['body_clearance_mm'] for a in slots)>-1.8
        assert slots[0]['body_clearance_mm']<0 and slots[2]['body_clearance_mm']<0
        assert report['substrate_clearance_mm']>=.31
        assert SYS['outer_mm']==[128,128,50]
    print(code,json.dumps(report))
    return outline,windows,slots,fp,b


if __name__=='__main__':
    for code in ('M2','E1S'):
        check(code)
