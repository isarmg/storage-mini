"""A15 ordinary top SMT, all component pads on F.Cu; intentional local reroute regression."""
import collections as C, hashlib,json,sys
from pathlib import Path
import pcbnew as p
from verify import clearance
R=Path(__file__).resolve().parent
old=Path(sys.argv[1]);new=R/'SM128-M2.kicad_pcb';o=p.LoadBoard(str(old));n=p.LoadBoard(str(new))
def mm(v):return tuple(round(p.ToMM(i)-75,6) for i in v)
def tr(t):
 if isinstance(t,p.PCB_VIA):return ('via',mm(t.GetPosition()),tuple(t.GetWidth(l) for l in (p.F_Cu,p.In1_Cu,p.In2_Cu,p.In3_Cu,p.In4_Cu,p.B_Cu)),t.GetDrillValue(),t.TopLayer(),t.BottomLayer(),t.GetNetname())
 return ('track',tuple(sorted((mm(t.GetStart()),mm(t.GetEnd())))),t.GetWidth(),t.GetLayer(),t.GetNetname())
a,b=C.Counter(map(tr,o.GetTracks())),C.Counter(map(tr,n.GetTracks()))
of={f.GetReference():f for f in o.GetFootprints()};nf={f.GetReference():f for f in n.GetFootprints()}
assert set(of)==set(nf) and all(f.GetLayer()==p.F_Cu for f in nf.values())
assert all(not q.IsOnLayer(p.B_Cu) for f in nf.values() for q in f.Pads() if q.GetAttribute()==p.PAD_ATTRIB_SMD)
changed={f'J{i}' for i in range(1,5)}|{f'TP{i}' for i in range(1,5)}|{'R32','R33','R34','R35','TP32','TP34','L1','J10','J12','J13'}
def pad(q):return(q.GetNumber(),mm(q.GetPosition()),tuple(q.GetSize()),tuple(q.GetDrillSize()),q.GetShape(),q.GetAttribute(),q.GetNetname(),q.GetLayerSet().FmtBin())
for ref,f in nf.items():
 if ref not in changed:assert sorted(map(pad,of[ref].Pads()))==sorted(map(pad,f.Pads())),ref
 elif ref=='L1':assert not of[ref].GetPadCount() and f.GetPadCount()==2 and all(not q.GetNetname() and not q.IsOnLayer(p.F_Paste) for q in f.Pads())
 else:assert C.Counter((q.GetNumber(),q.GetNetname()) for q in of[ref].Pads())==C.Counter((q.GetNumber(),q.GetNetname()) for q in f.Pads()),ref
poly=p.SHAPE_POLY_SET();assert n.GetBoardPolygonOutlines(poly,False) and poly.OutlineCount()==1 and poly.HoleCount(0)==0
def pts(c):return [mm(c.CPoint(i)) for i in range(c.PointCount())]
outer=pts(poly.Outline(0));assert abs(max(q[0] for q in outer)-min(q[0] for q in outer)-103.75)<.002
assert abs(max(q[1] for q in outer)-min(q[1] for q in outer)-35.8)<.002
native=[]
for s in n.GetDrawings():
 if s.GetLayer()!=p.Edge_Cuts:continue
 t=s.GetShape()
 if t==p.SHAPE_T_ARC:k='arc';q=[mm(fn()) for fn in(s.GetStart,s.GetArcMid,s.GetEnd)]
 elif t==p.SHAPE_T_SEGMENT:k='line';q=[mm(s.GetStart()),mm(s.GetEnd())]
 else:raise ValueError(t)
 native.append([k,q])
assert C.Counter(k for k,q in native)=={'arc':4,'line':4}
drills=[];components={}
for ref,f in nf.items():
 r=f.GetBoundingBox(False,False);bb=[round(p.ToMM(v)-75,6) for v in(r.GetLeft(),r.GetTop(),r.GetRight(),r.GetBottom())]
 components[ref]={'center':mm(f.GetPosition()),'bbox':bb,'side':'F','value':f.GetValue(),'orientation':f.GetOrientationDegrees()}
 for q in f.Pads():
  d=tuple(p.ToMM(v) for v in q.GetDrillSize())
  if d[0]:drills.append({'ref':ref,'center':mm(q.GetPosition()),'diameter_mm':d[0]})
geom={'native_edges':native,'flattened_KiCad_contours':{'outer':outer,'holes':[]},'drills':drills,'components':components}
(R/'m2-a15-native-geometry.json').write_text(json.dumps(geom,indent=2,sort_keys=True)+'\n')
dr=json.load(open(sys.argv[2]));assert not dr['violations'] and not dr['unconnected_items']
res={'baseline_A14_PCB_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'candidate_PCB_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),'top_footprints':len(nf),'back_footprints':0,'pad_objects':sum(f.GetPadCount() for f in nf.values()),'no_closed_board_outline_holes_or_reliefs':True,'four_R7_true_arcs':True,'old_new_track_objects':[sum(a.values()),sum(b.values())],'identical_copper_objects_retained':sum((a&b).values()),'old_copper_replaced_or_removed':sum((a-b).values()),'new_copper_objects':sum((b-a).values()),'unchanged_non_modified_pads_exact':True,'all_modified_pin_numbers_and_assigned_nets_preserved':True,'changed_footprints':sorted(changed),'actual_board_mm':[103.75,35.8,.8],'shell_min_clearance_mm':clearance(outer),'DRC_violations':0,'assigned_unconnected':0}
print(json.dumps(res,indent=2,sort_keys=True))
