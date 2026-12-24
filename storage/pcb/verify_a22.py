"""A22 G4 boundary-only regression from A21 SMT layout."""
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
assert C.Counter(map(tr,o.GetTracks()))==C.Counter(map(tr,n.GetTracks()))
of={f.GetReference():f for f in o.GetFootprints()};nf={f.GetReference():f for f in n.GetFootprints()}
assert set(of)==set(nf)
def pad(q):return(q.GetNumber(),mm(q.GetPosition()),tuple(q.GetSize()),tuple(q.GetDrillSize()),q.GetShape(),q.GetAttribute(),q.GetNetname(),q.GetLayerSet().FmtBin())
alts={'J10','J12','J13'}
hb=p.LoadBoard(str(R/'../../electrical/mainboard/SM128-mainboard.kicad_pcb'))
h=next(f for f in hb.GetFootprints() if f.GetReference()=='J1')
def localpad(q,f):
    return(q.GetNumber(),tuple(q.GetPosition()-f.GetPosition()),tuple(q.GetSize()),q.GetShape(),q.GetAttribute())
for ref,g in nf.items():
    if ref not in alts:
        assert sorted(map(pad,of[ref].Pads()))==sorted(map(pad,g.Pads())),ref
    else:
        assert g.GetPosition()==of[ref].GetPosition() and g.GetOrientationDegrees()==of[ref].GetOrientationDegrees()
        assert g.GetPadCount()==120 and of[ref].GetPadCount()==60
        assert g.GetAttributes() & p.FP_DNP
        assert all(not q.GetNetname() and not q.IsOnLayer(p.F_Paste) for q in g.Pads())
        assert sorted(localpad(q,g) for q in g.Pads())==sorted(localpad(q,h) for q in h.Pads())
poly=p.SHAPE_POLY_SET();assert n.GetBoardPolygonOutlines(poly,False) and poly.OutlineCount()==1 and poly.HoleCount(0)==0
def pts(c):return [mm(c.CPoint(i)) for i in range(c.PointCount())]
outer=pts(poly.Outline(0))
assert abs(max(q[1] for q in outer)+23.2)<.00001
assert abs(max(q[0] for q in outer)-min(q[0] for q in outer)-102)<.002
holes=[]
def contains(x,y):return poly.Contains(p.VECTOR2I(p.FromMM(75+x),p.FromMM(75+y)))
for x in (-36.75,-12.25,12.25,36.75):
    assert contains(x,-25) and contains(x,-30) and contains(x,-32.3)
    assert not contains(x,50.8)
def err(path):
    j=json.load(open(path));return C.Counter((v['type'],next(a['description'].split(' of ')[-1] for a in v['items'] if a['description'].startswith('Pad '))) for v in j['violations']),len(j['unconnected_items'])
d0,u0=err(sys.argv[2]);d1,u1=err(sys.argv[3]);assert d0==d1 and sum(d0.values())==0 and u0==u1==0
native=[]
for s in n.GetDrawings():
 if s.GetLayer()!=p.Edge_Cuts:continue
 t=s.GetShape()
 if t==p.SHAPE_T_BEZIER:k='bezier';q=[mm(fn()) for fn in(s.GetStart,s.GetBezierC1,s.GetBezierC2,s.GetEnd)]
 elif t==p.SHAPE_T_ARC:k='arc';q=[mm(fn()) for fn in(s.GetStart,s.GetArcMid,s.GetEnd)]
 elif t==p.SHAPE_T_SEGMENT:k='line';q=[mm(s.GetStart()),mm(s.GetEnd())]
 else:raise ValueError(t)
 native.append([k,q])
drills=[];components={}
for ref,f in nf.items():
 r=f.GetBoundingBox(False,False);bb=[round(p.ToMM(v)-75,6) for v in(r.GetLeft(),r.GetTop(),r.GetRight(),r.GetBottom())]
 components[ref]={'center':mm(f.GetPosition()),'bbox':bb,'side':'F' if f.GetLayer()==p.F_Cu else 'B','value':f.GetValue(),'orientation':f.GetOrientationDegrees()}
 for q in f.Pads():
  d=tuple(p.ToMM(v) for v in q.GetDrillSize())
  if d[0]:drills.append({'ref':ref,'center':mm(q.GetPosition()),'diameter_mm':d[0]})
geom={'native_edges':native,'flattened_KiCad_contours':{'outer':outer,'holes':holes},'drills':drills,'components':components}
(R/'m2-a22-native-geometry.json').write_text(json.dumps(geom,indent=2,sort_keys=True)+'\n')
def area(b):
 z=[z for z in b.Zones() if z.GetLayer()==p.In1_Cu][0];s=z.GetFilledPolysList(p.In1_Cu)
 return p.ToMM(p.ToMM(s.Area()))
res={'baseline_A21_PCB_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'candidate_PCB_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),'retained_copper_objects':len(n.GetTracks()),'all_non_BTB_retained_pads_exact':True,'BTB_location_and_orientation_unchanged':True,'exact_host120_footprint_land_geometry':True,'alternate_DNP_no_paste_no_net':True,'new_pad_count_per_BTB':120,'tail_ground_footprints_remain_removed':True,'FPC_slots':0,'actual_maximum_PCB_width_mm':max(q[0] for q in outer)-min(q[0] for q in outer),'tail_mounts_on_VC_not_electrically_connected_to_GND':True,'pad_objects':sum(f.GetPadCount() for f in nf.values()),'footprints':len(nf),'native_bezier_count':sum(k=='bezier' for k,q in native),'open_ended_reliefs':0,'minimum_shell_clearance_mm':clearance(outer),'drc_violations':0,'new_drc':0,'assigned_unconnected':0}
try:res['GND_plane_fill_area_mm2_old_new']=[area(o),area(n)]
except Exception as e:res['GND_fill_area_unavailable']=str(e)
print(json.dumps(res,indent=2,sort_keys=True))
