"""Read-back checks for retained P3 lands and P7 mid-mount connectors."""
import math
from collections import Counter
import pcbnew as k


def check_p3(board,refs,meta,shell):
    contour=meta['outline']
    def mm(n):
        return round(k.ToMM(n),5)
    def point(p):
        return tuple(round(mm(n)-75,5) for n in p)
    def key(a,b):
        return tuple(sorted((tuple(a),tuple(b))))
    edges=Counter(key(point(e.GetStart()),point(e.GetEnd()))
                  for e in board.GetDrawings() if e.GetLayer()==k.Edge_Cuts)
    assert edges==Counter(key(a,b) for a,b in zip(contour,contour[1:]+contour[:1]))
    gap=-max(a*x+b*y+c for x,y in meta['base_outline'] for a,b,c in shell['inner_planes'])
    assert gap>=.9999 and meta['base_setback_mm']==1
    assert contour!=meta['base_outline'] and meta['usb_tabs']==[] and meta['usb_flush_lower_edge_y_mm']==61.9
    arcs=[e for e in board.GetDrawings() if e.GetLayer()==k.Edge_Cuts and e.GetShape()==k.SHAPE_T_ARC]
    assert len(arcs)==4
    assert {point(e.GetArcMid()) for e in arcs}=={(cx+dx,55.75) for cx in (-38,38) for dx in (-5.2,5.2)}
    for cx in (-38,38):
        for s in (-1,1):
            for dx,y in [(4.7,55.25),(4.7,56.25),(4.7,61.9),(7.50,61.9)]:
                assert [round(cx+s*dx,4),y] in contour
    assert abs(min(x for x,y in contour)+61)<.0005 and abs(max(x for x,y in contour)-61)<.0005
    assert abs(min(y for x,y in contour)+61)<.0005 and abs(max(y for x,y in contour)-61.9)<.0005
    assert all(y<=61 or abs(x)<=45.5 for x,y in contour)
    assert key((30.5,61.9),(-30.5,61.9)) in edges
    def coords(f,z):
        return tuple(mm(v) for v in z.GetPosition()-f.GetPosition())
    def copper(ref):
        f=refs[ref]
        flags=k.FP_EXCLUDE_FROM_BOM|k.FP_EXCLUDE_FROM_POS_FILES
        assert f.GetAttributes()&flags==flags and f.GetLayer()==k.F_Cu
        assert all(z.GetNetCode()==0 for z in f.Pads()),ref
        return [z for z in f.Pads() if z.IsOnLayer(k.F_Cu) and z.GetNumber()]
    def array(ref,rows,nx,dx,dy,dia):
        f=refs[ref]
        result={}
        for z in copper(ref):
            assert z.GetShape()==k.PAD_SHAPE_CIRCLE
            assert tuple(map(mm,z.GetSize()))==(dia,dia)
            name=z.GetNumber()
            row=name.rstrip('0123456789')
            col=int(name[len(row):])
            assert name not in result and 1<=col<=nx
            xy=(round((col-(nx+1)/2)*dx,5),round((rows.index(row)-(len(rows)-1)/2)*dy,5))
            assert coords(f,z)==xy,(ref,name,coords(f,z),xy)
            result[name]=xy
        return result
    rows='A B C D E F G H J K L M N P R T U V W Y AA'.split()
    for ref in ('U21','U22','U23','U24'):
        p=array(ref,rows,15,.8,.7,.38)
        assert len(p)==315 and p['A1']==(-5.6,-7) and p['AA15']==(5.6,7)
    rows+=['AB','AC']
    p=array('U26',rows,18,.8,.8,.35)
    assert len(p)==291 and p['A1']==(-6.8,-8.8) and p['AC18']==(6.8,8.8)
    counts=Counter(n.rstrip('0123456789') for n in p)
    assert [counts[r] for r in rows]==[10,10,18,12,18,5,16,10,16,10,16,10,16,10,16,10,16,4,18,12,18,10,10]
    assert 'F6' in p and 'K6' not in p and 'V6' not in p
    u4={int(z.GetNumber()):z for z in copper('U4')}
    assert set(u4)==set(range(1,54))
    assert tuple(map(mm,u4[53].GetSize()))==(4.7,4.7)
    for i,x,y in [(1,-2.875,-2.4),(14,-2.4,2.875),(27,2.875,2.4),(40,2.4,-2.875),(53,0,0)]:
        assert coords(refs['U4'],u4[i])==(x,y)
    for ref,cx in [('J3',-38),('J4',38)]:
        f=refs[ref]
        assert point(f.GetPosition())==(cx,57.625)
        assert str(f.GetFPID().GetLibItemName())=='JAE_DX07BD24JJ4R1100_mid'
        pads=copper(ref)
        assert Counter(z.GetNumber() for z in pads)==Counter([s+str(i) for s in 'AB' for i in range(1,13)]+['SH']*8)
        def xy(z):
            x,y=point(z.GetPosition())
            return round(x-cx,5),y
        def drill(z):return tuple(map(mm,z.GetDrillSize()))
        holes=[z for z in f.Pads() if z.GetAttribute()==k.PAD_ATTRIB_NPTH]
        assert sorted((xy(z),drill(z)) for z in holes)==[
            ((-4.25,54.2),(.85,.85)),((4.25,54.2),(1.15,.85))]
        slots=[z for z in pads if z.GetNumber()=='SH']
        assert {(xy(z),drill(z)) for z in slots}=={
            ((s*x,y),(w,h)) for s in (-1,1) for x,y,w,h in [
            (4.4,52.575,1.5,.75),(6.25,54.3,.75,1.5),(6.25,57.35,.75,1.7),(6.25,60.05,.75,1.7)]}
        for z in slots:
            assert tuple(map(mm,z.GetSize()))==tuple(round(dim+.6,4) for dim in drill(z))
        signals={z.GetNumber():z for z in pads if z.GetNumber()!='SH'}
        for i in range(12):
            for name,x,y,h in [(f'A{i+1}',-2.625,52.95,.9),(f'B{12-i}',-2.875,54.55,.8)]:
                z=signals[name]
                assert xy(z)==(x+i*.5,y)
                assert tuple(map(mm,z.GetSize()))==(.27,h)
                assert round(55.25-(y+h/2),5)>=.30
    print(f'P7: 122 x 122 core, flush lower edge without local protrusions, 2 JAE mid-mount sockets, Z 25.00, 4 R0.5 arcs, wall gap {gap:.4f} mm.')
