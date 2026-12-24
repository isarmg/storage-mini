"""A4 rear edge removal regression against the formal A3 board.
Usage: /usr/bin/python3 verify_m2_a4.py OLD_PCB OLD_DRC NEW_DRC
"""
import collections, json, pathlib, sys
import pcbnew as p
from verify import clearance

HERE = pathlib.Path(__file__).resolve().parent
old = p.LoadBoard(sys.argv[1])
new = p.LoadBoard(str(HERE / 'SM128-M2.kicad_pcb'))
def point(v):
    return int(v.x), int(v.y)
def track(t):
    if isinstance(t,p.PCB_VIA):
        return ('via',point(t.GetPosition()),tuple(t.GetWidth(l) for l in (p.F_Cu,p.In1_Cu,p.In2_Cu,p.In3_Cu,p.In4_Cu,p.B_Cu)),t.GetDrillValue(),t.TopLayer(),t.BottomLayer(),t.GetNetname())
    return ('track',tuple(sorted((point(t.GetStart()),point(t.GetEnd())))),t.GetWidth(),t.GetLayer(),t.GetNetname())
def pad(a):
    return (a.GetNumber(),point(a.GetPosition()),point(a.GetSize()),point(a.GetDrillSize()),a.GetShape(),a.GetAttribute(),a.GetNetname(),a.GetLayerSet().FmtBin())
def fp(b):
    return {f.GetReference():(point(f.GetPosition()),f.GetOrientationDegrees(),f.GetValue(),f.GetLayer(),sorted(map(pad,f.Pads()))) for f in b.GetFootprints()}
assert fp(old)==fp(new) and len(fp(new))==39
assert collections.Counter(map(track,old.GetTracks()))==collections.Counter(map(track,new.GetTracks()))
def contours(b):
    poly=p.SHAPE_POLY_SET()
    assert b.GetBoardPolygonOutlines(poly,False) and poly.OutlineCount()==1 and poly.HoleCount(0)==5
    def pts(c): return [[round(p.ToMM(c.CPoint(i).x)-75,6),round(p.ToMM(c.CPoint(i).y)-75,6)] for i in range(c.PointCount())]
    return {'outer':pts(poly.Outline(0)),'holes':[pts(poly.Hole(0,i)) for i in range(5)]},poly
a,pa=contours(old); b,pb=contours(new)
assert a['holes']==b['holes']
assert sorted(q for q in a['outer'] if q[1]<48)==sorted(q for q in b['outer'] if q[1]<48)
def inside(poly,x,y):return poly.Contains(p.VECTOR2I(round((x+75)*1e6),round((y+75)*1e6)))
for x in (-42,-40,-38,-36,-34,34,36,38,40,42):
    for y in (49.5,50,52,54,56,58.7):
        assert not inside(pa,x,y) and inside(pb,x,y),(x,y)
for x in range(-46,47):
    assert inside(pb,x,58.79) and not inside(pb,x,58.81)
assert clearance(b['outer'])>0
def area(q):
    return abs(sum(x*v-y*u for (x,y),(u,v) in zip(q,q[1:]+q[:1])))/2
def drc(path):
    j=json.load(open(path))
    def key(i):return (i['type'],i['severity'],i['description'],tuple(sorted((k['description'],k['pos']['x'],k['pos']['y']) for k in i['items'])))
    return collections.Counter(map(key,j['violations'])),len(j['unconnected_items'])
u,uc=drc(sys.argv[2]);v,vc=drc(sys.argv[3])
assert u==v and sum(v.values())==10 and uc==vc==0
assert {k[0] for k in v}=={'copper_edge_clearance'}
def z(b):
    return [(k.GetNetname(),k.GetLayer(),k.GetFilledArea()/1e12) for k in b.Zones()]
assert len(z(old))==len(z(new))==1 and z(old)[0][:2]==z(new)[0][:2]==('GND',p.In1_Cu)
report={'base':'2ee24122601aa569dda3cd2612523d08e4c711e2','footprints_preserved':39,'pad_objects_preserved':sum(len(v[-1]) for v in fp(new).values()),'tracks_vias_preserved':len(list(new.GetTracks())),'drive_windows_preserved':5,'front_and_other_edges_preserved':True,'rear_straight_span_mm':[-46.6,46.6,58.8],'removed_slot_probes':60,'continuous_edge_probes':93,'board_area_change_mm2':round(area(b['outer'])-area(a['outer']),6),'substrate_clearance_mm':clearance(b['outer']),'ground_plane_area_before_mm2':z(old)[0][2],'ground_plane_area_after_mm2':z(new)[0][2],'drc_existing':sum(v.values()),'drc_new':0,'assigned_unconnected':0}
(HERE/'m2-a4-geometry.json').write_text(json.dumps(b,indent=2,sort_keys=True)+'\n')
print(json.dumps(report,indent=2,sort_keys=True))
