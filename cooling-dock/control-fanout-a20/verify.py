#!/usr/bin/python3
import pcbnew as p,pathlib,json,re,math,sys,collections
R=pathlib.Path(__file__).resolve().parent;D=R.parent
sys.path.insert(0,str(D/'control-connectors-a15'))
from search import dist,rect,xy,gap
A=p.LoadBoard(str(D/'control-observation-a19/DOCK-CENTRAL-OBSERVATION-A19.kicad_pcb'));B=p.LoadBoard(str(R/'DOCK-CENTRAL-FANOUT-A20.kicad_pcb'));A.BuildConnectivity();B.BuildConnectivity()
FA={f.GetReference():f for f in A.GetFootprints()};FB={f.GetReference():f for f in B.GetFootprints()};assert FA.keys()==FB.keys() and len(FA)==290
moves={'C513','TP501','TP502','TP503','R511','R512','R513'}
def uid(q):return q.m_Uuid.AsString()
def fp(f):return (uid(f),f.GetValue(),str(f.GetFPID().GetLibItemName()),xy(f.GetPosition()),f.GetOrientationDegrees(),f.GetAttributes(),f.IsFlipped())
def pads(f):return {uid(q):(q.GetNumber(),q.GetNetname(),xy(q.GetPosition()),xy(q.GetSize()),xy(q.GetDrillSize()),q.GetShape(),q.GetAttribute(),tuple(q.GetLayerSet().Seq()),q.GetOrientationDegrees())for q in f.Pads()}
for r,f in FA.items():
 g=FB[r];assert fp(f)[:3]==fp(g)[:3] and fp(f)[5:]==fp(g)[5:] and f.GetAttributes()&p.FP_DNP
 oldp,newp=pads(f),pads(g);assert oldp.keys()==newp.keys()
 for k,z in oldp.items():
  q=newp[k];assert z[:2]==q[:2] and z[3:8]==q[3:8]
  if r not in moves:assert z==q
 if r not in moves:assert fp(f)==fp(g)
assert {r for r in FA if fp(FA[r])!=fp(FB[r])}==moves
def item(t):
 v=(t.GetClass(),t.GetNetname(),t.GetLayerName(),xy(t.GetStart()),xy(t.GetEnd()))
 if t.GetClass()=='PCB_VIA':
  q=p.Cast_to_PCB_VIA(t);return v+(q.GetWidth(p.F_Cu),q.GetDrillValue(),q.TopLayer(),q.BottomLayer())
 return v+(t.GetWidth(),)
old={uid(t):item(t)for t in A.GetTracks()};new={uid(t):item(t)for t in B.GetTracks()}
removed=json.loads((R/'removed-copper.json').read_text());rid={a['uuid']for a in removed};assert len(old)==820 and len(rid)==7 and set(old)-set(new)==rid and all(new[k]==old[k]for k in old if k not in rid)
for a in removed:
 q=old[a['uuid']];assert q==('PCB_TRACK',a['net'],a['layer'],tuple(a['start']),tuple(a['end']),p.FromMM(a['width']))
added=[t for t in B.GetTracks()if uid(t)not in old];assert all(t.GetNetname()in ('GND','PD_HOLD_3V3','HGATE_LOW_OBS','DGATE_LOW_OBS','HGATE_ACTIVE_OBS')for t in added)
nv=[];nt=[]
for t in added:
 if t.GetClass()=='PCB_VIA':
  z=p.Cast_to_PCB_VIA(t);assert z.GetWidth(p.F_Cu)==p.FromMM(.6) and z.GetDrillValue()==p.FromMM(.3) and z.TopLayer()==p.F_Cu and z.BottomLayer()==p.B_Cu
  nv.append(z)
 else:assert t.GetLayer()in (p.F_Cu,p.B_Cu) and t.GetWidth()==p.FromMM(.2);nt.append(t)
assert not B.Zones()
def outline(b):return sorted((uid(v),v.GetShape(),xy(v.GetStart()),xy(v.GetEnd()))for v in b.GetDrawings())
assert outline(A)==outline(B)
def pad(F,r,k):return next(q for q in F[r].Pads()if q.GetNumber()==k)
def group(b,F,r,k):return sorted(set((i.GetParentFootprint().GetReference(),i.GetNumber())for i in b.GetConnectivity().GetConnectedItems(pad(F,r,k))if isinstance(i,p.PAD)))
oldg=sorted([('C513','2'),('U507','9'),('U507','10'),('U507','11'),('U507','15')]);g=sorted(oldg+[('R511','2'),('R512','2'),('R513','2')])
sig=[sorted([(f'U507',u),(r,'1'),(tp,'1')])for u,r,tp in [('14','R511','TP501'),('13','R512','TP502'),('12','R513','TP503')]]
for r,f in FA.items():
 for q in f.Pads():
  if not q.GetNetname():continue
  k=q.GetNumber();a=group(A,FA,r,k);b=group(B,FB,r,k);t=(r,k)
  if t in g:assert a==(oldg if t in oldg else[t]) and b==g,(t,a,b)
  elif any(t in s for s in sig):assert a==[t] and b==next(s for s in sig if t in s),(t,a,b)
  else:assert a==b,(t,a,b)
assert group(B,FB,'C513','1')==[('C513','1'),('U507','16')]
def high(n):return n in {'GATE_COMMON_SOURCE','GATE_MON_ISO5','GATE_MON_ISO_OK','GATE_MON_VLOW_REF','GATE_MON_VACTIVE_REF','HGATE_MON_DIV','DGATE_MON_DIV','GATE_GATE_Q1','GATE_GATE_Q2','GATE_DGATE','GATE_HGATE','GATE_VS_OR','GATE_VCAP','GATE_CONVERTER_VBUS_ISOLATED','GATE_PORT_VBUS_ISOLATED','GATE_OV_SPLIT','GATE_OV_BROAD','GATE_DISCH_DRAIN','GATE_DSEG1','GATE_DSEG2','GATE_DSEG3','PORT_SAFE0_DIV','48V_RAW','BAT_48V_GUARDED','VBUS_RAW','PPHV_ISOLATED','CTRL_HOST_COM','CTRL_HOST_NO','CTRL_COMP_COM','CTRL_COMP_NO'}or 'FLOAT'in n or '48V'in n or 'VBUS'in n
hbody=[];hp=[]
for r,f in FB.items():
 hi=[q for q in f.Pads()if high(q.GetNetname()) or(r=='U507'and q.GetNumber()in tuple(str(z)for z in range(1,9)))]
 if hi:
  if r!='U507':hbody.append((r,rect(f.GetCourtyard(p.B_CrtYd if f.IsFlipped()else p.F_CrtYd).BBox())))
  hp.extend((r,q.GetNumber(),q.GetNetname(),rect(q.GetBoundingBox()))for q in hi)
near=[];bn=[];other=[];via_pad=[];edge=[];tracklength=collections.defaultdict(float)
for t in added:
 a,b=xy(t.GetStart()),xy(t.GetEnd());rad=.3 if t.GetClass()=='PCB_VIA'else.1
 edge.append((min(a[1],b[1])-rad,t.GetNetname(),uid(t)))
 for r,k,n,q in hp:near.append((dist(a,b,q)-rad,r,k,n,t.GetNetname(),a,b))
 for r,q in hbody:bn.append((dist(a,b,q)-rad,r,t.GetNetname(),a,b))
 if t.GetClass()=='PCB_TRACK':tracklength[t.GetNetname()]+=math.dist(a,b)
 for f in FB.values():
  for q in f.Pads():
   rr=rect(q.GetBoundingBox());d=dist(a,b,rr)-rad
   if t.GetClass()=='PCB_VIA':via_pad.append((d,f.GetReference(),q.GetNumber(),q.GetNetname(),t.GetNetname(),a))
   if (t.GetClass()=='PCB_VIA'or q.IsOnLayer(t.GetLayer()))and q.GetNetname()!=t.GetNetname():other.append((d,f.GetReference(),q.GetNumber(),q.GetNetname(),t.GetNetname(),a,b))
assert min(near)[0]>=4.3 and min(bn)[0]>=1 and min(via_pad)[0]>=.05-1e-8
# All routes lie in top straight-outline span; actual y=0 edge used for new local routes/pads.
assert min(edge)[0]>=.25
def courtyard(f):return f.GetCourtyard(p.F_CrtYd)
moved={}
for r in sorted(moves):
 f=FB[r];c=courtyard(f);rr=rect(c.BBox());nearbody=[];over=[];pc=[];hpnear=[];hbn=[]
 for k,z in FB.items():
  if k==r or z.IsFlipped():continue
  q=courtyard(z)
  if q.IsEmpty():continue
  inter=p.SHAPE_POLY_SET();inter.BooleanIntersection(c,q)
  if inter.Area()>1e4:over.append((k,inter.Area()/1e12))
  nearbody.append((gap(rr,rect(q.BBox())),k))
 for q in f.Pads():
  pr=rect(q.GetBoundingBox())
  for t in B.GetTracks():
   if uid(t) not in old:continue
   if t.GetClass()=='PCB_VIA':rad=p.ToMM(p.Cast_to_PCB_VIA(t).GetWidth(p.F_Cu))/2
   elif t.GetLayer()==p.F_Cu:rad=p.ToMM(t.GetWidth())/2
   else:continue
   pc.append((dist(xy(t.GetStart()),xy(t.GetEnd()),pr)-rad,q.GetNumber(),t.GetNetname()))
  for k,n,s,v in hp:hpnear.append((gap(pr,v),k,n,s,q.GetNumber()))
 for k,v in hbody:hbn.append((gap(rr,v),k))
 assert not over and min(pc)[0]>=.2-1e-8
 moved[r]=dict(old=fp(FA[r]),new=fp(f),courtyard_polygon_intersections=over,nearest_courtyards=sorted(nearbody)[:3],closest_old_copper_edge_mm=min(pc),pad_to_high_bbox_mm=min(hpnear),courtyard_to_other_high_bbox_mm=min(hbn),pad_top_straight_edge_clearance_mm=min(rect(q.GetBoundingBox())[1]for q in f.Pads()))
def rr_contains(q,pt):
 x0,y0,x1,y1=rect(q.GetBoundingBox());rad=p.ToMM(q.GetRoundRectCornerRadius());x,y=pt
 dx=max(x0+rad-x,x-(x1-rad),0);dy=max(y0+rad-y,y-(y1-rad),0)
 return dx*dx+dy*dy<=rad*rad+1e-14
def path_measure(pts,s,t):
 def exit_distance(points,q):
  acc=0.
  for a,b in zip(points,points[1:]):
   L=math.dist(a,b)
   if rr_contains(q,b):acc+=L;continue
   assert rr_contains(q,a)
   lo,hi=0.,1.
   for _ in range(60):
    f=(lo+hi)/2;v=tuple(x+f*(y-x)for x,y in zip(a,b))
    if rr_contains(q,v):lo=f
    else:hi=f
   return acc+L*(lo+hi)/2
  raise AssertionError('path did not exit')
 total=sum(math.dist(a,b)for a,b in zip(pts,pts[1:]));src=exit_distance(pts,s);dst=exit_distance(list(reversed(pts)),t)
 return dict(center_to_center_route_mm=total,exposed_between_exact_pad_edges_mm=total-src-dst,straight_pad_center_distance_mm=math.dist(pts[0],pts[-1]))
plan=json.loads((R/'local-plan.json').read_text())['tracks']
P=json.loads((R/'parts.json').read_text());expected={(a['ref'],k):v for a in P for k,v in a['pins'].items()}
for a in P:
 f=FB[a['ref']];assert xy(f.GetPosition())==(a['x'],a['y'])or math.dist(xy(f.GetPosition()),(a['x'],a['y']))<1.1e-6
 assert {q.GetNumber():q.GetNetname()for q in f.Pads()if q.GetNetname()}==a['pins']
s=(R/'DOCK-CENTRAL-FANOUT-A20.net').read_text().split('\n\t(nets',1)[1];actual={}
for block in re.split(r'\n\t\t\(net\n',s)[1:]:
 n=re.search(r'\(name "([^"]+)"\)',block)[1].lstrip('/')
 for k in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)',block):actual[k]=n
assert {k:v for k,v in actual.items()if not v.startswith('unconnected-')}==expected
drc=json.loads((R/'drc.json').read_text());assert not drc['violations']
out=dict(footprints=len(FB),pads=sum(len(f.Pads())for f in FB.values()),all_DNP=True,all_footprint_pad_UUIDs_net_identity_exact=True,other_283_footprints_exact=True,moved=moved,old_copper_total=len(old),removed_explicit_segments=len(removed),unchanged_old_copper_UUID_geometry_net_exact=len(old)-len(removed),added_tracks=len(nt),added_vias=len(nv),total_copper_objects=len(new),zones=len(B.Zones()),outline_exact=True,all_other_assigned_physical_clusters_exact=True,old_local_gnd_group_preserved_extended=g,new_independent_diagnostic_groups=sig,unchanged_vcc_group=group(B,FB,'C513','1'),new_other_pad_bbox_clearance_min_mm=min(other),new_min_high_pad_bbox_clearance_mm=min(near),high_pad_count=len(hp),high_other_courtyard_count=len(hbody),new_min_other_high_courtyard_bbox_clearance_mm=min(bn),new_via_annulus_to_any_pad_bbox_min_mm=min(via_pad),new_via_drill_to_any_pad_bbox_min_mm=min(via_pad)[0]+.15,new_copper_top_straight_edge_min_mm=min(edge),added_trace_centerline_lengths_mm=dict(tracklength),bypass_supply_path=path_measure(plan[0][2],pad(FB,'U507','16'),pad(FB,'C513','1')),bypass_return_path=path_measure(plan[1][2],pad(FB,'U507','15'),pad(FB,'C513','2')),schematic_endpoints=len(actual),assigned_endpoints=len(expected),physical_drc_violations=len(drc['violations']),global_unconnected=len(drc['unconnected_items']))
(R/'validation.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,indent=2))
