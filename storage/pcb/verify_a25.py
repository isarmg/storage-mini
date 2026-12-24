"""A25 electrical/geometry readback, immutable A22 board as baseline.
Use KiCad Python. No edits to PCB; writes native component geometry for CAD.
"""
import collections as C,hashlib,json,sys,math,heapq
from pathlib import Path
import pcbnew as p
from verify import clearance
R=Path(__file__).resolve().parent
old=Path(sys.argv[1]);new=R/'SM128-M2.kicad_pcb';o=p.LoadBoard(str(old));n=p.LoadBoard(str(new))
def mm(v):return tuple(round(p.ToMM(i)-75,6) for i in v)
def tr(t):
 if isinstance(t,p.PCB_VIA):return ('via',mm(t.GetPosition()),tuple(t.GetWidth(l) for l in (p.F_Cu,p.In1_Cu,p.In2_Cu,p.In3_Cu,p.In4_Cu,p.B_Cu)),t.GetDrillValue(),t.TopLayer(),t.BottomLayer(),t.GetNetname())
 return ('track',tuple(sorted((mm(t.GetStart()),mm(t.GetEnd())))),t.GetWidth(),t.GetLayer(),t.GetNetname())
assert not(C.Counter(map(tr,o.GetTracks()))-C.Counter(map(tr,n.GetTracks())))
of={f.GetReference():f for f in o.GetFootprints()};nf={f.GetReference():f for f in n.GetFootprints()}
replaced={'U1','L1','U11','U12','U13','U14'}
def pad(q):return(q.GetNumber(),mm(q.GetPosition()),tuple(q.GetSize()),tuple(q.GetDrillSize()),q.GetShape(),q.GetAttribute(),q.GetNetname(),q.GetLayerSet().FmtBin())
for ref,f in of.items():
 if ref not in replaced:
  g=nf[ref]
  assert f.GetPosition()==g.GetPosition() and f.GetOrientationDegrees()==g.GetOrientationDegrees(),ref
  assert sorted(map(pad,f.Pads()))==sorted(map(pad,g.Pads())),ref
assert all(f.GetLayer()==p.F_Cu for f in nf.values())
def edge(b):
 r=[]
 for s in b.GetDrawings():
  if s.GetLayer()!=p.Edge_Cuts:continue
  t=s.GetShape()
  if t==p.SHAPE_T_BEZIER:k='bezier';q=[mm(fn()) for fn in(s.GetStart,s.GetBezierC1,s.GetBezierC2,s.GetEnd)]
  elif t==p.SHAPE_T_ARC:k='arc';q=[mm(s.GetStart()),mm(s.GetArcMid()),mm(s.GetEnd())]
  elif t==p.SHAPE_T_SEGMENT:k='line';q=[mm(s.GetStart()),mm(s.GetEnd())]
  else:raise ValueError(t)
  r.append([k,q])
 return r
assert edge(n)==edge(o)
poly=p.SHAPE_POLY_SET();assert n.GetBoardPolygonOutlines(poly,False) and poly.OutlineCount()==1 and poly.HoleCount(0)==0
def pts(c):return [mm(c.CPoint(i)) for i in range(c.PointCount())]
outer=pts(poly.Outline(0))
def net(f,k):return f.FindPadByNumber(str(k)).GetNetname()
assert net(nf['U3'],6)==net(nf['U1'],2)==net(nf['U1'],11)=='M2_12V_PROT'
assert net(nf['U1'],6)==net(nf['U1'],7)==net(nf['L1'],1)=='M2_BUCK_SW'
assert net(nf['L1'],2)=='M2_3V3_BUS'
assert net(nf['U1'],15)==net(nf['R52'],1)=='M2_BUCK_EN' and net(nf['R52'],2)=='GND'
for i in range(1,5):
 f=nf[f'U{10+i}'];s=f'S{i}_3V3'
 assert net(f,5)=='M2_3V3_BUS' and net(f,6)==s and net(f,1)==net(nf[f'R{71+10*i}'],1)==f'S{i}_EN'
 assert net(nf[f'R{71+10*i}'],2)=='GND'
 assert net(f,9)==net(nf[f'R{70+10*i}'],1)==f'S{i}_ILM'
 assert all(net(f,j)=='' for j in (3,4,10))
 for pin in (2,4,12,14,16,18,70,72,74):assert net(nf[f'J{i}'],pin)==s
 for q in range(1,5):
  if q!=i:assert all(x.GetNetname()!=s for x in nf[f'J{q}'].Pads())
assert all(f.GetAttributes()&p.FP_DNP for r,f in nf.items() if r in replaced or r not in of)
d=json.load(open(sys.argv[2]));assert not d['violations'] and not d['unconnected_items']
drills=[];components={}
for ref,f in nf.items():
 r=f.GetBoundingBox(False,False);bb=[round(p.ToMM(v)-75,6) for v in(r.GetLeft(),r.GetTop(),r.GetRight(),r.GetBottom())]
 components[ref]={'center':mm(f.GetPosition()),'bbox':bb,'side':'F','value':f.GetValue(),'orientation':f.GetOrientationDegrees(),'footprint':str(f.GetFPID().GetLibItemName())}
 for q in f.Pads():
  drill=tuple(p.ToMM(v) for v in q.GetDrillSize())
  if drill[0]:drills.append({'ref':ref,'center':mm(q.GetPosition()),'diameter_mm':drill[0]})
for a,f in nf.items():
 for b,g in nf.items():
  if a<b:assert not f.GetBoundingBox(False,False).Intersects(g.GetBoundingBox(False,False)),(a,b)
geom={'native_edges':edge(n),'flattened_KiCad_contours':{'outer':outer,'holes':[]},'drills':drills,'components':components}
(R/'m2-a25-native-geometry.json').write_text(json.dumps(geom,indent=2,sort_keys=True)+'\n')
def resistance(layer,name,a,b,thick):
 adj=C.defaultdict(list)
 for t in n.GetTracks():
  if isinstance(t,p.PCB_VIA) or t.GetLayer()!=layer or t.GetNetname()!=name:continue
  u,v=mm(t.GetStart()),mm(t.GetEnd());length=math.dist(u,v);w=p.ToMM(t.GetWidth())
  r=.017241*(1+.00393*60)*length/(1000*w*thick)
  adj[u].append((v,r,length));adj[v].append((u,r,length))
 Q=[(0.,0.,a)];best={a:0.}
 while Q:
  r,l,u=heapq.heappop(Q)
  if u==b:return {'resistance_ohm_at_80C_assumed_copper':r,'length_mm':l,'copper_thickness_mm_assumed':thick}
  if r>best[u]:continue
  for v,w,ll in adj[u]:
   if r+w<best.get(v,math.inf):best[v]=r+w;heapq.heappush(Q,(r+w,l+ll,v))
 raise ValueError((layer,name,a,b))
def parallel(a,b):return 1/(1/a+1/b)
calc=[]
for i,(cx,cy,tx) in enumerate([(-45,-39.5,-36.75),(-17,-38.1,-12.25),(30.5,-38.2,12.25),(44,-39.5,36.75)],1):
 s=f'S{i}_3V3';a=(round(cx+1.45,6),round(cy+2.25,6));a2=(a[0],round(a[1]+.8,6));b=(tx,-35.65);c=(tx,-26.6)
 r=[resistance(p.In3_Cu,s,a,b,.018),resistance(p.B_Cu,s,a2,b,.035),resistance(p.In2_Cu,s,b,c,.018),resistance(p.B_Cu,s,b,c,.035),resistance(p.In3_Cu,s,b,c,.018)]
 R1,R2,R3,R4,R5=[q['resistance_ohm_at_80C_assumed_copper'] for q in r]
 req=parallel(R1,R2)+1/(1/R3+1/R4+1/R5)
 calc.append({'slot':i,'actual_routes':r,'parallel_trace_resistance_ohm':req,'estimated_trace_drop_V_2p12A':req*2.12,'estimated_efuse_hot_drop_V_45mohm':.045*2.12,'not_including_plane_pads_vias_terminals':True})
areas={};plane_geos={}
for z in n.Zones():
 if z.GetNetname()!='M2_3V3_BUS':continue
 zz=z.GetFilledPolysList(z.GetLayer());out=[]
 for k in range(zz.OutlineCount()):out.append({'outer':pts(zz.COutline(k)),'holes':[pts(zz.CHole(k,h)) for h in range(zz.HoleCount(k))]})
 areas[str(z.GetLayer())]=p.ToMM(p.ToMM(zz.Area()));plane_geos[str(z.GetLayer())]=out
plane_geos['bus_vias']=[mm(t.GetPosition()) for t in n.GetTracks() if isinstance(t,p.PCB_VIA) and t.GetNetname()=='M2_3V3_BUS'];(R/'m2-a25-bus-plane.json').write_text(json.dumps(plane_geos,separators=(',',':'))+'\n')
area=sum(areas.values())
res={'baseline_PCB_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'candidate_PCB_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),'old_copper_objects_retained_exact':len(o.GetTracks()),'new_total_copper_objects':len(n.GetTracks()),'all_other_old_footprint_pads_and_position_exact':True,'new_DNP':sorted(r for r in nf if r in replaced or r not in of),'actual_footprints':len(nf),'actual_pad_objects':sum(f.GetPadCount() for f in nf.values()),'all_top_mounted':True,'native_edges_exact_A22':True,'minimum_shell_clearance_mm':clearance(outer),'common_3V3_plane_copper_mm2':area,'plane_layer_areas_mm2':areas,'drc_violations':0,'assigned_unconnected':0,'branch_power_nets_isolated_by_assignments':True,'branch_trace_DC_drop_study':calc,'qualified_for_power_up':False}
print(json.dumps(res,indent=2,sort_keys=True))
