"""A6: four-slot 97 mm trimmed board verification against A5.
Run with KiCad Python: verify_m2_a6.py OLD_PCB OLD_DRC NEW_DRC
"""
import collections,json,pathlib,sys,math
import numpy as np
import pcbnew as p
from verify import clearance
import m2_outline_a6 as M
R=pathlib.Path(__file__).resolve().parent
old=p.LoadBoard(sys.argv[1]);new=p.LoadBoard(str(R/'SM128-M2.kicad_pcb'))
def pt(v):return int(v.x),int(v.y)
def mm(v):return [round(p.ToMM(i)-75,6) for i in pt(v)]
def track(t):
 if isinstance(t,p.PCB_VIA):return ('via',pt(t.GetPosition()),tuple(t.GetWidth(l) for l in (p.F_Cu,p.In1_Cu,p.In2_Cu,p.In3_Cu,p.In4_Cu,p.B_Cu)),t.GetDrillValue(),t.TopLayer(),t.BottomLayer(),t.GetNetname())
 return ('track',tuple(sorted((pt(t.GetStart()),pt(t.GetEnd())))),t.GetWidth(),t.GetLayer(),t.GetNetname())
def pad(a):return (a.GetNumber(),pt(a.GetPosition()),pt(a.GetSize()),pt(a.GetDrillSize()),a.GetShape(),a.GetAttribute(),a.GetNetname(),a.GetLayerSet().FmtBin())
def fp(b):return {f.GetReference():(pt(f.GetPosition()),f.GetOrientationDegrees(),f.GetValue(),f.GetLayer(),sorted(map(pad,f.Pads()))) for f in b.GetFootprints()}
fo,fn=fp(old),fp(new)
assert set(fo)-set(fn)=={'J5','H5','TP5','U15'} and all(fo[k]==v for k,v in fn.items())
to,tn=collections.Counter(map(track,old.GetTracks())),collections.Counter(map(track,new.GetTracks()))
assert not tn-to and sum((to-tn).values())==39
# Removed objects are exactly those in the vertical J5 region.
for k in to-tn:
    x=[k[1][0]] if k[0]=='via' else [q[0] for q in k[1]]
    assert min(x)>p.FromMM(75+34),k
def polys(b):
 z=p.SHAPE_POLY_SET();assert b.GetBoardPolygonOutlines(z,False) and z.OutlineCount()==1 and z.HoleCount(0) in (4,6)
 def q(c):return [mm(c.CPoint(i)) for i in range(c.PointCount())]
 return {'outer':q(z.Outline(0)),'holes':[q(z.Hole(0,i)) for i in range(z.HoleCount(0))]}
a,b=polys(old),polys(new)
assert len(a['holes'])==6 and len(b['holes'])==4
assert all(q in a['holes'] for q in b['holes'])
assert np.max(abs(np.max(b['outer'],axis=0)-[36,61]))<.001 and np.max(abs(np.min(b['outer'],axis=0)+[-(-61),61]))<.001
assert clearance(b['outer'])>=.999
def edges(board):
 result=[]
 for s in board.GetDrawings():
  if s.GetLayer()!=p.Edge_Cuts:continue
  t=s.GetShape()
  if t==p.SHAPE_T_BEZIER: xy=[mm(get()) for get in (s.GetStart,s.GetBezierC1,s.GetBezierC2,s.GetEnd)];kind='bezier'
  elif t==p.SHAPE_T_ARC:xy=[mm(get()) for get in (s.GetStart,s.GetArcMid,s.GetEnd)];kind='arc'
  elif t==p.SHAPE_T_SEGMENT:xy=[mm(s.GetStart()),mm(s.GetEnd())];kind='line'
  else:raise ValueError(t)
  result.append([kind,xy])
 return result
native=edges(new)
def canon(kind,q):
    q=tuple(tuple(round(float(v),6) for v in z) for z in q)
    return kind,min(q,q[::-1])
actual=collections.Counter(canon(k,v) for k,v in native)
expected=collections.Counter(canon(k,v) for k,v in M.profile())
assert not (expected-actual),(expected-actual)
assert sum(k=='bezier' for k,v in native)==sum(k=='bezier' for k,v in M.profile())
assert sum(k=='bezier' for k,v in edges(old))==121
# Exact old window primitives: after subtracting the outer boundary, all are retained.
# Readback windows above are also an independent polygon check.
def drc(path):
 j=json.load(open(path))
 def key(i):return (i['type'],i['severity'],tuple(sorted((k['description'],k['pos']['x'],k['pos']['y']) for k in i['items'] if k['description'].startswith('Pad '))))
 return collections.Counter(map(key,j['violations'])),len(j['unconnected_items'])
u,uc=drc(sys.argv[2]);v,vc=drc(sys.argv[3])
assert sum(u.values())==10 and sum(v.values())==8 and uc==vc==0 and not v-u
assert all(' of J5 ' in k[2][0][0] for k in u-v)
assert {k[0] for k in v}=={'copper_edge_clearance'}
# KiCad picks a different adjacent segment/arc as representative for two identical old pad/window pairs.
import re
def actual_gaps(path):
 j=json.load(open(path));return {next(k['description'] for k in i['items'] if k['description'].startswith('Pad ')):float(re.search(r'actual ([0-9.]+) mm',i['description']).group(1)) for i in j['violations']}
assert {round(x,4) for x in actual_gaps(sys.argv[3]).values()}<={.135,.4497}
def zs(b):return [(z.GetNetname(),z.GetLayer(),z.GetFilledArea()/1e12) for z in b.Zones()]
def area(q):return abs(sum(x*v-y*u for (x,y),(u,v) in zip(q,q[1:]+q[:1])))/2
res={'base':'7ff957fa48d8ac3c4751c8d2d04d917f12989a6c','board_nominal_mm':[97,122,.8],'left_shell_profile_normal_offset_from_outer_mm':3,'native_cubic_bezier_count':sum(k=='bezier' for k,v in native),'native_g4_source_fit_span_limit_mm':.0005,'min_inner_wall_clearance_mm':clearance(b['outer']),'remaining_footprints_preserved':len(fp(new)),'remaining_pad_objects_preserved':sum(len(i[-1]) for i in fp(new).values()),'tracks_vias_preserved':len(list(new.GetTracks())),'windows_preserved':4,'bridge_through_hole_removed':True,'removed_footprints':sorted(set(fo)-set(fn)),'removed_copper_objects':39,'ground_zones_before_after':[zs(old),zs(new)],'outer_area_change_mm2':round(area(b['outer'])-area(a['outer']),5),'substrate_area_change_mm2':round(area(b['outer'])-area(a['outer'])-sum(area(q) for q in b['holes'])+sum(area(q) for q in a['holes']),5),'existing_drc':8,'removed_J5_DRC':2,'new_drc':0,'assigned_unconnected':0}
(R/'m2-a6-native-geometry.json').write_text(json.dumps({'native_edges':native,'flattened_KiCad_contours':b},indent=2,sort_keys=True)+'\n')
print(json.dumps(res,indent=2,sort_keys=True))
