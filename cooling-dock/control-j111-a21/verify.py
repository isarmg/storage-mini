#!/usr/bin/python3
import pcbnew as p,pathlib,json,re,math,hashlib,sys
R=pathlib.Path(__file__).resolve().parent;D=R.parent
sys.path.insert(0,str(D/'control-connectors-a15'))
from search import dist,rect,xy,gap,ptseg,inter
A=p.LoadBoard(str(D/'control-fanout-a20/DOCK-CENTRAL-FANOUT-A20.kicad_pcb'));B=p.LoadBoard(str(R/'DOCK-CENTRAL-J111-A21.kicad_pcb'));A.BuildConnectivity();B.BuildConnectivity()
FA={f.GetReference():f for f in A.GetFootprints()};FB={f.GetReference():f for f in B.GetFootprints()};assert FA.keys()==FB.keys()and len(FA)==290
moved={'J111','TP333','TP335','TP336','TP339'}
def uid(q):return q.m_Uuid.AsString()
def fp(f):return(uid(f),f.GetValue(),str(f.GetFPID().GetLibItemName()),xy(f.GetPosition()),f.GetOrientationDegrees(),f.GetAttributes(),f.IsFlipped())
def pads(f):return {uid(q):(q.GetNumber(),q.GetNetname(),xy(q.GetPosition()),xy(q.GetSize()),xy(q.GetDrillSize()),q.GetShape(),q.GetAttribute(),tuple(q.GetLayerSet().Seq()),q.GetOrientationDegrees())for q in f.Pads()}
for r,f in FA.items():
 g=FB[r];assert uid(f)==uid(g) and fp(f)[5:]==fp(g)[5:] and f.GetAttributes()&p.FP_DNP
 old,new=pads(f),pads(g);assert old.keys()==new.keys()
 for k,a in old.items():
  b=new[k];assert a[:2]==b[:2]
  if r=='J111'and a[0]!='MP':assert a==b,(a,b)
  elif r!='J111':assert a[3:]==b[3:]
  if r not in moved:assert a==b
 if r not in moved:assert fp(f)==fp(g)
assert {r for r in FA if fp(FA[r])!=fp(FB[r])}==moved
assert xy(FA['J111'].GetPosition())==(60,18)and xy(FB['J111'].GetPosition())==(56.2,18)
assert FA['J111'].GetOrientationDegrees()==FB['J111'].GetOrientationDegrees()==90
name='JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertical';lib=pathlib.Path('/usr/share/kicad/footprints/Connector_JST.pretty')
model=p.FootprintLoad(str(lib),name);model.SetPosition(FB['J111'].GetPosition());model.SetOrientationDegrees(90)
def physical_pads(f):return sorted((q.GetNumber(),xy(q.GetPosition()),xy(q.GetSize()),q.GetShape(),q.GetAttribute(),tuple(q.GetLayerSet().Seq()),q.GetOrientationDegrees())for q in f.Pads())
assert physical_pads(model)==physical_pads(FB['J111'])
def item(t):
 v=(t.GetClass(),t.GetNetname(),t.GetLayerName(),xy(t.GetStart()),xy(t.GetEnd()))
 if t.GetClass()=='PCB_VIA':
  q=p.Cast_to_PCB_VIA(t);return v+(q.GetWidth(p.F_Cu),q.GetDrillValue(),q.TopLayer(),q.BottomLayer())
 return v+(t.GetWidth(),)
old={uid(t):item(t)for t in A.GetTracks()};new={uid(t):item(t)for t in B.GetTracks()};assert old==new and len(new)==903 and not B.Zones()
def outline(b):return sorted((uid(v),v.GetShape(),xy(v.GetStart()),xy(v.GetEnd()))for v in b.GetDrawings())
assert outline(A)==outline(B)
def group(b,F,r,k):
 q=next(q for q in F[r].Pads()if q.GetNumber()==k)
 return sorted(set((i.GetParentFootprint().GetReference(),i.GetNumber())for i in b.GetConnectivity().GetConnectedItems(q)if isinstance(i,p.PAD)))
for r,f in FA.items():
 for q in f.Pads():
  if q.GetNetname():assert group(A,FA,r,q.GetNumber())==group(B,FB,r,q.GetNumber()),(r,q.GetNumber())
for r in moved-{'J111'}:assert group(A,FA,r,'1')==group(B,FB,r,'1')==[(r,'1')]
groups={k:group(B,FB,'J111',k)for k in ('1','2','3','4')};assert all(len(v)>1 for v in groups.values())
def high(n):return n in {'GATE_COMMON_SOURCE','GATE_MON_ISO5','GATE_MON_ISO_OK','GATE_MON_VLOW_REF','GATE_MON_VACTIVE_REF','HGATE_MON_DIV','DGATE_MON_DIV','GATE_GATE_Q1','GATE_GATE_Q2','GATE_DGATE','GATE_HGATE','GATE_VS_OR','GATE_VCAP','GATE_CONVERTER_VBUS_ISOLATED','GATE_PORT_VBUS_ISOLATED','GATE_OV_SPLIT','GATE_OV_BROAD','GATE_DISCH_DRAIN','GATE_DSEG1','GATE_DSEG2','GATE_DSEG3','PORT_SAFE0_DIV','48V_RAW','BAT_48V_GUARDED','VBUS_RAW','PPHV_ISOLATED','CTRL_HOST_COM','CTRL_HOST_NO','CTRL_COMP_COM','CTRL_COMP_NO'}or 'FLOAT'in n or '48V'in n or 'VBUS'in n
def edges(poly):
 out=[]
 for j in range(poly.OutlineCount()):
  c=poly.COutline(j);pts=[xy(c.CPoint(i))for i in range(c.PointCount())]
  out+=list(zip(pts,pts[1:]+pts[:1]))
 return out
def polygon_gap(a,b):
 d=1e9
 for x,y in edges(a):
  for z,w in edges(b):
   if inter(x,y,z,w):return 0.
   d=min(d,ptseg(x,z,w),ptseg(y,z,w),ptseg(z,x,y),ptseg(w,x,y))
 return d
def assess(board,F):
 hp=[];hb=[]
 for r,f in F.items():
  hi=[q for q in f.Pads()if high(q.GetNetname())or(r=='U507'and q.GetNumber()in tuple(str(k)for k in range(1,9)))]
  if hi:hb.append((r,rect(f.GetCourtyard(p.B_CrtYd if f.IsFlipped()else p.F_CrtYd).BBox())))
  hp.extend((r,q.GetNumber(),q.GetNetname(),rect(q.GetBoundingBox()))for q in hi)
 out={}
 for r in sorted(moved):
  f=F[r];c=f.GetCourtyard(p.F_CrtYd);rr=rect(c.BBox())
  hpnear=[(gap(rect(q.GetBoundingBox()),v),k,n,s,q.GetNumber())for q in f.Pads()for k,n,s,v in hp]
  hbn=[(gap(rr,v),k)for k,v in hb];courts=[];actual_gaps=[];cross=[];pnear=[]
  for k,z in F.items():
   if k==r or z.IsFlipped():continue
   g=z.GetCourtyard(p.F_CrtYd)
   if g.IsEmpty():continue
   i=p.SHAPE_POLY_SET();i.BooleanIntersection(c,g)
   if i.Area()>1e4:cross.append((k,i.Area()/1e12))
   d=gap(rr,rect(g.BBox()));courts.append((d,k))
   if d<1:actual_gaps.append((polygon_gap(c,g),k))
  for q in f.Pads():
   if r=='J111'and q.GetNumber()!='MP':continue
   pr=rect(q.GetBoundingBox())
   for t in board.GetTracks():
    if t.GetClass()=='PCB_VIA':rad=p.ToMM(p.Cast_to_PCB_VIA(t).GetWidth(p.F_Cu))/2
    elif t.GetLayer()==p.F_Cu:rad=p.ToMM(t.GetWidth())/2
    else:continue
    pnear.append((dist(xy(t.GetStart()),xy(t.GetEnd()),pr)-rad,q.GetNumber(),t.GetNetname(),uid(t)))
  out[r]=dict(high_pad_count=len(hp),high_body_count=len(hb),pad_to_high_bbox_mm=min(hpnear),courtyard_to_high_bbox_mm=min(hbn),courtyard_polygon_intersections=cross,closest_courtyards=sorted(courts)[:4],actual_polygon_gaps_near=sorted(actual_gaps)[:4],unrouted_or_MP_pad_to_existing_F_copper_min_mm=min(pnear))
 return out
oa,na=assess(A,FA),assess(B,FB)
for r,v in na.items():assert not v['courtyard_polygon_intersections'] and v['unrouted_or_MP_pad_to_existing_F_copper_min_mm'][0]>=.2-1e-8 and v['courtyard_to_high_bbox_mm'][0]>=5.33 and v['pad_to_high_bbox_mm'][0]>=6.5,(r,v)
def fab_body(f):
 pts=[]
 for z in f.GraphicalItems():
  if isinstance(z,p.PCB_SHAPE)and z.GetLayer()==p.F_Fab and z.GetShape()==p.SHAPE_T_SEGMENT:pts.extend([xy(z.GetStart()),xy(z.GetEnd())])
 return [min(x for x,y in pts),min(y for x,y in pts),max(x for x,y in pts),max(y for x,y in pts)]
fo,fn=fab_body(FA['J111']),fab_body(FB['J111']);print('FAB',fo,fn)
assert fo==[58.4,13.875,62.45,22.125]and fn==[53.7,13.875,57.95,22.125]
P=json.loads((R/'parts.json').read_text());expected={(a['ref'],k):v for a in P for k,v in a['pins'].items()}
for a in P:
 f=FB[a['ref']];assert math.dist(xy(f.GetPosition()),(a['x'],a['y']))<1.1e-6
 assert {q.GetNumber():q.GetNetname()for q in f.Pads()if q.GetNetname()}==a['pins']
s=(R/'DOCK-CENTRAL-J111-A21.net').read_text().split('\n\t(nets',1)[1];actual={}
for block in re.split(r'\n\t\t\(net\n',s)[1:]:
 n=re.search(r'\(name "([^"]+)"\)',block)[1].lstrip('/')
 for k in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)',block):actual[k]=n
assert {k:v for k,v in actual.items()if not v.startswith('unconnected-')}==expected
drc=json.loads((R/'drc.json').read_text());assert not drc['violations']
out=dict(footprints=len(FB),pads=sum(len(f.Pads())for f in FB.values()),all_DNP=True,all_footprint_pad_UUIDs_net_identity_exact=True,other_285_footprints_exact=True,moved_old={r:fp(FA[r])for r in sorted(moved)},moved_new={r:fp(FB[r])for r in sorted(moved)},J111_old_pads=pads(FA['J111']),J111_new_pads=pads(FB['J111']),J111_all_four_signal_pad_positions_size_net_UUID_exact=True,J111_native_library_pattern_exact=True,J111_native_library_SHA256=hashlib.sha256((lib/(name+'.kicad_mod')).read_bytes()).hexdigest(),J111_old_actual_FFab_body_pcb=fo,J111_new_actual_FFab_body_pcb=fn,J111_original_pin_physically_connected_cluster_counts={k:len(v)for k,v in groups.items()},all_four_moved_TPs_singleton_exact=True,all_assigned_physical_clusters_exact=True,old_copper_UUID_geometry_net_exact=len(old),added_tracks=0,added_vias=0,zones=len(B.Zones()),outline_exact=True,original=oa,revised=na,schematic_endpoints=len(actual),assigned_endpoints=len(expected),physical_drc_violations=len(drc['violations']),global_unconnected=len(drc['unconnected_items']))
(R/'validation.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,indent=2))
