"""Read-back checks for the P3 lands and local edge extensions."""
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
    gap=-max(a*x+b*y+c for x,y in contour for a,b,c in shell['inner_planes'])
    assert gap>1.0
    assert max(y for x,y in contour)==60.1
    assert [33,59.4] in contour and [-42.6,58.4] in contour
    assert all(p in contour for p in meta['base_outline'] if p[1]<50 or abs(p[0])<33 or abs(p[0])>43)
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
    for ref in ('J3','J4'):
        f=refs[ref]
        pads=copper(ref)
        left=ref=='J3'
        pins=[1,4,5,6,7,8,9,12] if left else list(range(1,13))
        assert Counter(z.GetNumber() for z in pads)==Counter([s+str(i) for s in 'AB' for i in pins]+['SH']*4)
        holes=[z for z in f.Pads() if z.GetAttribute()==k.PAD_ATTRIB_NPTH]
        assert sorted((point(z.GetPosition())[1],mm(z.GetDrillSize().x)) for z in holes)==(
            [(49.95,.8),(57.1,.8)] if left else [(50.3,1.1),(57.9,1.0)])
        slots=[z for z in pads if z.GetNumber()=='SH']
        assert {point(z.GetPosition()) for z in slots}==(
            {(x,y) for x in (-40.03,-35.97) for y in (50.3,56.4)} if left else
            {(x,y) for x in (35,41) for y in (50.05,58.15)})
        assert all(tuple(map(mm,z.GetDrillSize()))==(.6,1.2 if left else 1.65) for z in slots)
        signals={z.GetNumber():point(z.GetPosition()) for z in pads if z.GetNumber()!='SH'}
        assert signals['A1']==((-37.125,50.92) if left else (39.1375,51.375))
        assert signals['B1']==((-38.86,56.12) if left else (36.8625,56.875))
        # The whole pad and drill field fits on a rectangular strip of FR4.
        x1,x2,y2=(-42.6,-33.4,59.1) if left else (33,43,60.1)
        for z in pads+holes:
            x,y=point(z.GetPosition())
            w,h=map(mm,z.GetSize())
            assert x1+.7<=x-w/2 and x+w/2<=x2-.7 and y+h/2<=y2-.7
    print(f'P3: 4 x 315 memory balls, 291 SSD balls, 52+EP, 40 USB contacts. Nominal wall clearance {gap:.3f} mm.')
