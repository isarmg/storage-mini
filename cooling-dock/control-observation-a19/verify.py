#!/usr/bin/python3
"""Audit exactly eight local F.Cu tracks, old copper, unchanged schematic/map and physical clusters."""
import pcbnew as p,pathlib,json,re,math,hashlib,sys
R=pathlib.Path(__file__).resolve().parent;D=R.parent
sys.path.insert(0,str(D/'control-connectors-a15'))
from search import dist,rect,xy,gap
A=p.LoadBoard(str(D/'control-iso-a18/DOCK-CENTRAL-ISO-A18.kicad_pcb'));B=p.LoadBoard(str(R/'DOCK-CENTRAL-OBSERVATION-A19.kicad_pcb'));A.BuildConnectivity();B.BuildConnectivity()
FA={f.GetReference():f for f in A.GetFootprints()};FB={f.GetReference():f for f in B.GetFootprints()};assert FA.keys()==FB.keys()and len(FA)==290
def uid(q):return q.m_Uuid.AsString()
def fp(f):return (uid(f),f.GetValue(),str(f.GetFPID().GetLibItemName()),xy(f.GetPosition()),f.GetOrientationDegrees(),f.GetAttributes(),f.IsFlipped())
def pads(f):return {uid(q):(q.GetNumber(),q.GetNetname(),xy(q.GetPosition()),xy(q.GetSize()),xy(q.GetDrillSize()),q.GetShape(),q.GetAttribute(),tuple(q.GetLayerSet().Seq()),q.GetOrientationDegrees())for q in f.Pads()}
assert all(fp(f)==fp(FB[r])and pads(f)==pads(FB[r])and f.GetAttributes()&p.FP_DNP for r,f in FA.items()if r!='C1306')
a,b=FA['C1306'],FB['C1306'];assert fp(a)[:4]==fp(b)[:4] and a.GetOrientationDegrees()==0 and b.GetOrientationDegrees()==180 and fp(a)[5:]==fp(b)[5:]
pa,pb=pads(a),pads(b);assert pa.keys()==pb.keys()
for k,x in pa.items():
 y=pb[k];assert x[:2]==y[:2] and x[3:8]==y[3:8] and abs((x[8]-y[8])%360-180)<1e-8
old_court=a.GetCourtyard(p.F_CrtYd);new_court=b.GetCourtyard(p.F_CrtYd);assert rect(old_court.BBox())==rect(new_court.BBox())
i=p.SHAPE_POLY_SET();i.BooleanIntersection(old_court,new_court);assert abs(i.Area()-old_court.Area())<10 and abs(i.Area()-new_court.Area())<10
assert sorted(x[2] for x in pa.values())==sorted(x[2] for x in pb.values())
# rotate symmetry: exact same copper pad XY set, swapped identities according to unchanged nets.

def item(t):
 v=(t.GetClass(),t.GetNetname(),t.GetLayerName(),xy(t.GetStart()),xy(t.GetEnd()))
 if t.GetClass()=='PCB_VIA':
  q=p.Cast_to_PCB_VIA(t);return v+(q.GetWidth(p.F_Cu),q.GetDrillValue(),q.TopLayer(),q.BottomLayer())
 return v+(t.GetWidth(),)
old={uid(t):item(t)for t in A.GetTracks()};new={uid(t):item(t)for t in B.GetTracks()};assert all(new[k]==v for k,v in old.items())and len(old)==812 and not B.Zones()
added=[t for t in B.GetTracks()if uid(t)not in old];assert len(added)==8 and all(t.GetLayer()==p.F_Cu and t.GetClass()=='PCB_TRACK'and t.GetWidth()==p.FromMM(.2)and t.GetNetname()in ('GND','PD_HOLD_3V3')for t in added)
def outline(b):return sorted((uid(v),v.GetShape(),xy(v.GetStart()),xy(v.GetEnd()))for v in b.GetDrawings())
assert outline(A)==outline(B)
def group(b,F,r,k):
 q=next(q for q in F[r].Pads()if q.GetNumber()==k)
 return sorted(set((i.GetParentFootprint().GetReference(),i.GetNumber())for i in b.GetConnectivity().GetConnectedItems(q)if isinstance(i,p.PAD)))
g1=sorted([('U306','5'),('C1306','1')]);g2=sorted([('U306','2'),('C1306','2')])
for r,f in FA.items():
 for q in f.Pads():
  if not q.GetNetname():continue
  k=q.GetNumber();a=group(A,FA,r,k);b=group(B,FB,r,k)
  if (r,k)in g1+g2:assert a==[(r,k)] and b==(g1 if(r,k)in g1 else g2),(r,k,a,b)
  else:assert a==b,(r,k,a,b)
def high(n):return n in {'GATE_COMMON_SOURCE','GATE_MON_ISO5','GATE_MON_ISO_OK','GATE_MON_VLOW_REF','GATE_MON_VACTIVE_REF','HGATE_MON_DIV','DGATE_MON_DIV','GATE_GATE_Q1','GATE_GATE_Q2','GATE_DGATE','GATE_HGATE','GATE_VS_OR','GATE_VCAP','GATE_CONVERTER_VBUS_ISOLATED','GATE_PORT_VBUS_ISOLATED','GATE_OV_SPLIT','GATE_OV_BROAD','GATE_DISCH_DRAIN','GATE_DSEG1','GATE_DSEG2','GATE_DSEG3','PORT_SAFE0_DIV','48V_RAW','BAT_48V_GUARDED','VBUS_RAW','PPHV_ISOLATED','CTRL_HOST_COM','CTRL_HOST_NO','CTRL_COMP_COM','CTRL_COMP_NO'}or 'FLOAT'in n or '48V'in n or 'VBUS'in n
hbody=[];hp=[]
for r,f in FB.items():
 hi=[q for q in f.Pads()if high(q.GetNetname()) or(r=='U507'and q.GetNumber()in tuple(str(z)for z in range(1,9)))]
 if hi:
  if True:hbody.append((r,rect(f.GetCourtyard(p.B_CrtYd if f.IsFlipped()else p.F_CrtYd).BBox())))
  hp.extend((r,q.GetNumber(),q.GetNetname(),rect(q.GetBoundingBox()))for q in hi)
near=[];bn=[];other=[];xs=[]
for t in added:
 a,b=xy(t.GetStart()),xy(t.GetEnd());rad=.1;xs.extend([a[0]-rad,b[0]-rad])
 for r,k,n,q in hp:near.append((dist(a,b,q)-rad,r,k,n,t.GetNetname(),a,b))
 for r,q in hbody:bn.append((dist(a,b,q)-rad,r,t.GetNetname(),a,b))
 for f in FB.values():
  for q in f.Pads():
   if q.IsOnLayer(p.F_Cu) and q.GetNetname()!=t.GetNetname():other.append((dist(a,b,rect(q.GetBoundingBox()))-rad,f.GetReference(),q.GetNumber(),q.GetNetname()))
assert min(xs)>=63.5625-1e-8 and min(near)[0]>=1 and min(bn)[0]>=1
def pad(r,k):return next(q for q in FB[r].Pads()if q.GetNumber()==k)
def rr_contains(q,pt):
 # Exact axis-aligned roundrect footprint; all four endpoint pads have orthogonal orientation.
 x0,y0,x1,y1=rect(q.GetBoundingBox());rad=p.ToMM(q.GetRoundRectCornerRadius());x,y=pt
 dx=max(x0+rad-x,x-(x1-rad),0);dy=max(y0+rad-y,y-(y1-rad),0)
 return dx*dx+dy*dy<=rad*rad+1e-14
# Measure centreline exposed length from exact rounded-rectangle pad boundary to target.
def path_measure(pts,s,t):
 def length(a,b):return math.dist(a,b)
 def exit_distance(points,q):
  acc=0.
  for a,b in zip(points,points[1:]):
   L=length(a,b)
   if rr_contains(q,b):acc+=L;continue
   assert rr_contains(q,a)
   lo,hi=0.,1.
   for _ in range(60):
    f=(lo+hi)/2;v=tuple(x+f*(y-x)for x,y in zip(a,b))
    if rr_contains(q,v):lo=f
    else:hi=f
   return acc+L*(lo+hi)/2
  raise AssertionError('path did not exit')
 total=sum(length(a,b)for a,b in zip(pts,pts[1:]));src=exit_distance(pts,s);dst=exit_distance(list(reversed(pts)),t)
 return dict(center_to_center_route_mm=total,centreline_inside_source_pad_mm=src,centreline_inside_target_pad_mm=dst,exposed_between_exact_pad_edges_mm=total-src-dst,straight_pad_center_distance_mm=math.dist(pts[0],pts[-1]))
plan=json.loads((R/'route-plan.json').read_text())
P=json.loads((R/'parts.json').read_text());OP=json.loads((D/'control-iso-a18/parts.json').read_text());assert len(P)==len(OP)
for x,y in zip(OP,P):assert x==y if x['ref']!='C1306'else dict(x,angle=180)==y
expected={(a['ref'],k):v for a in P for k,v in a['pins'].items()}
s=(R/'DOCK-CENTRAL-OBSERVATION-A19.net').read_text().split('\n\t(nets',1)[1];actual={}
for block in re.split(r'\n\t\t\(net\n',s)[1:]:
 n=re.search(r'\(name "([^"]+)"\)',block)[1].lstrip('/')
 for k in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)',block):actual[k]=n
assert {k:v for k,v in actual.items()if not v.startswith('unconnected-')}==expected
drc=json.loads((R/'drc.json').read_text());assert not drc['violations']
out=dict(footprints=len(FB),pads=sum(len(f.Pads())for f in FB.values()),all_DNP=True,all_footprint_pad_UUIDs_net_identity_exact=True,other_289_footprint_positions_pads_exact=True,C1306_center_exact=xy(FA['C1306'].GetPosition()),C1306_courtyard_polygon_exact=True,C1306_old_pads=pa,C1306_new_pads=pb,old_copper_UUID_geometry_net_exact=len(old),added_tracks=len(added),total_copper_objects=len(new),added_vias=0,zones=len(B.Zones()),outline_exact=True,all_other_assigned_physical_clusters_exact=True,new_physical_groups=[g1,g2],other_F_pad_bbox_clearance_min_mm=min(other),new_min_high_pad_bbox_clearance_mm=min(near),high_pad_count=len(hp),high_other_courtyard_count=len(hbody),new_min_other_high_courtyard_bbox_clearance_mm=min(bn),new_track_min_x_edge_mm=min(xs),bypass_supply_path=path_measure(plan[0][1],pad('U306','5'),pad('C1306','1')),bypass_return_path=path_measure(plan[1][1],pad('U306','2'),pad('C1306','2')),schematic_endpoints=len(actual),assigned_endpoints=len(expected),physical_drc_violations=len(drc['violations']),global_unconnected=len(drc['unconnected_items']))
(R/'validation.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,indent=2))
