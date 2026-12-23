"""Independently inspect P4 trial lands, terminal groups and stencil layers."""
from collections import Counter
import pcbnew as k


def check_p4(refs,meta):
    def mm(i):
        return round(k.ToMM(i),5)
    def dims(z):
        box=z.GetBoundingBox()
        return mm(box.GetWidth()),mm(box.GetHeight())
    def point(f,z):
        return tuple(mm(i) for i in z.GetPosition()-f.GetPosition())
    def corners(z):
        poly=z.GetCustomShapeAsPolygon()
        assert poly.OutlineCount()==1
        outline=poly.COutline(0)
        assert outline.PointCount()==5
        return {tuple(mm(v) for v in outline.CPoint(i)) for i in range(5)}
    def read(ref):
        f=refs[ref]
        assert f.GetFPID().GetLibNickname()=='SM128_P4'
        flags=k.FP_EXCLUDE_FROM_POS_FILES|k.FP_EXCLUDE_FROM_BOM
        assert f.GetAttributes()&flags==flags
        assert bool(f.GetAttributes()&k.FP_DNP)==(ref=='U8')
        assert f.GetOrientationDegrees()==0 and f.GetLayer()==k.F_Cu
        assert all(p.GetNetCode()==0 for p in f.Pads())
        cu=[z for z in f.Pads() if z.IsOnLayer(k.F_Cu)]
        assert all(z.GetNumber() and z.IsOnLayer(k.F_Mask) for z in cu)
        paste=[z for z in f.Pads() if z.IsOnLayer(k.F_Paste)]
        return f,cu,paste

    records={a['ref']:a for a in meta['components']}
    assert [(records[r]['x'],records[r]['y'],records[r]['w'],records[r]['d'])
            for r in ('J7','U8')]==[(-17,46,14,6),(38,44.1,5,6.5)]
    f,cu,paste=read('J7')
    assert len(cu)==len(paste)==14
    assert all(not z.IsOnLayer(k.F_Paste) for z in cu)
    assert Counter(z.GetNumber() for z in cu)==Counter(
        ['PL','PR']*4+['A1','A2','A3','B1','B2','B3'])
    for z in cu:
        name=z.GetNumber()
        x,y=point(f,z)
        if name in ('PL','PR'):
            assert (x<0)==(name=='PL')
            assert (abs(x),abs(y),dims(z)) in (
                (1.46,1.06,(1.5,.42)),(2.4,.525,(.46,.71)))
            assert len(corners(z))==5
        else:
            assert dims(z)==(.20,.47)
            assert y==(-1.035 if name[0]=='A' else 1.035)
            assert x==.4*(int(name[1])-2)
        w,h=dims(z)
        assert abs(x)-w/2>=2.09999 or abs(y)-h/2>=.79999
    expected={(x,y,(.19,.44)) for x in (-.4,0,.4) for y in (-1.03,1.03)}
    expected|={(sx*x,sy*y,wh) for sx in (-1,1) for sy in (-1,1)
               for x,y,wh in [(1.45,1.065,(1.46,.37)),(2.41,.52,(.41,.64))]}
    assert {(*point(f,z),dims(z)) for z in paste}==expected

    f,cu,paste=read('U8')
    pin={z.GetNumber():z for z in cu}
    assert len(cu)==33 and len(paste)==38
    assert set(pin)=={'EP'}|{str(i) for i in range(1,33)}
    assert point(f,pin['EP'])==(0,0)
    assert corners(pin['EP'])=={(-.775,-1.25),(-.425,-1.60),(.775,-1.6),
                                (.775,1.6),(-.775,1.6)}
    for n in range(1,33):
        z=pin[str(n)]
        x,y=point(f,z)
        if 1<=n<=11 or 17<=n<=27:
            assert dims(z)==(.25,.2)
            assert (x,y)==((-1.225,(n-6)*4/10) if n<=11 else (1.225,(22-n)*4/10))
        else:
            assert dims(z)==(.2,.30)
            assert (x,y)==(((n-14)*4/10,2.025) if n<=16 else ((30-n)*4/10,-2.025))
        assert z.IsOnLayer(k.F_Paste)
    assert not pin['EP'].IsOnLayer(k.F_Paste)
    assert {(*point(f,z),dims(z)) for z in paste if not z.GetNumber()}=={
        (x,y,(.52,.8)) for x in (-.325,.325) for y in (-.96,0,.96)}
    print('P4: J7 6 signal + 8 power/nail lands, U8 linear redriver 32+EP (DNP), paste and exclusion checks passed.')
