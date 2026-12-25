#!/usr/bin/python3
import pcbnew as p,pathlib,json,re,collections,hashlib,math
from search import dist,rect,xy
R=pathlib.Path(__file__).resolve().parent;D=R.parent
A=p.LoadBoard(str(D/'control-watchdog-a14/DOCK-CENTRAL-WATCHDOG-A14.kicad_pcb'));B=p.LoadBoard(str(R/'DOCK-CENTRAL-CONNECTORS-A15.kicad_pcb'))
A.BuildConnectivity();B.BuildConnectivity()
fa={f.GetReference():f for f in A.GetFootprints()};fb={f.GetReference():f for f in B.GetFootprints()};assert set(fa)==set(fb)
assert len(fb)==290
def pid(a):return a.m_Uuid.AsString()
def puk(a):return (a.GetParentFootprint().GetReference(),a.GetNumber())
def padinfo(a):return (a.GetNumber(),a.GetNetname(),xy(a.GetPosition()),xy(a.GetSize()),xy(a.GetDrillSize()),a.GetShape(),a.GetAttribute(),tuple(a.GetLayerSet().Seq()))
def fpinfo(f):return (f.GetValue(),str(f.GetFPID().GetLibItemName()),xy(f.GetPosition()),f.GetOrientationDegrees(),f.GetAttributes())
for ref,f in fa.items():
 g=fb[ref];assert pid(f)==pid(g) and f.GetAttributes()&p.FP_DNP and g.GetAttributes()&p.FP_DNP
 old={pid(x):x for x in f.Pads()};new={pid(x):x for x in g.Pads()};assert old.keys()==new.keys()
 for k,x in old.items():
  y=new[k];assert (x.GetNumber(),x.GetNetname())==(y.GetNumber(),y.GetNetname())
  if ref!='J118':assert padinfo(x)==padinfo(y),(ref,k)
 if ref!='J118':assert fpinfo(f)==fpinfo(g),(ref,fpinfo(f),fpinfo(g))
assert xy(fa['J118'].GetPosition())==xy(fb['J118'].GetPosition())==(44,22)
assert fa['J118'].GetOrientationDegrees()==0 and fb['J118'].GetOrientationDegrees()==180
name='JST_GH_BM07B-GHS-TBT_1x07-1MP_P1.25mm_Vertical';lib=pathlib.Path('/usr/share/kicad/footprints/Connector_JST.pretty')
model=p.FootprintLoad(str(lib),name);model.SetPosition(fb['J118'].GetPosition());model.SetOrientationDegrees(180)
def physical_pads(f):return sorted((v.GetNumber(),xy(v.GetPosition()),xy(v.GetSize()),v.GetShape(),v.GetAttribute(),tuple(v.GetLayerSet().Seq()))for v in f.Pads())
assert physical_pads(model)==physical_pads(fb['J118'])
assert fb['J118'].GetFPID().GetLibItemName()==name
def pads(f):return sorted((a.GetNumber(),a.GetNetname(),xy(a.GetPosition()),xy(a.GetSize()),pid(a))for a in f.Pads())
def outline(b):return sorted((pid(v),v.GetShape(),xy(v.GetStart()),xy(v.GetEnd()))for v in b.GetDrawings())
assert outline(A)==outline(B)
def item(t):
 v=(t.GetClass(),t.GetNetname(),t.GetLayerName(),xy(t.GetStart()),xy(t.GetEnd()))
 if t.GetClass()=='PCB_VIA':
  q=p.Cast_to_PCB_VIA(t);return v+(q.GetWidth(p.F_Cu),q.GetDrillValue(),q.TopLayer(),q.BottomLayer())
 return v+(t.GetWidth(),)
old={pid(t):item(t)for t in A.GetTracks()};new={pid(t):item(t)for t in B.GetTracks()};assert old==new and len(new)==803 and not B.Zones()
# Preserve original physical connected pad clusters for every assigned pad, not just net name.
def clusters(b,ff):
 c=b.GetConnectivity();return {pid(q):sorted(set(pid(i)for i in c.GetConnectedItems(q)if isinstance(i,p.PAD)))for f in ff.values()for q in f.Pads()if q.GetNetname()}
assert clusters(A,fa)==clusters(B,fb)
C=B.GetConnectivity()
for r in ('J118','J119'):
 for q in fb[r].Pads():
  if q.GetNetname(): assert [pid(i)for i in C.GetConnectedItems(q)if isinstance(i,p.PAD)]==[pid(q)]
# New actual pad to all old F copper through vias (including own net) as isolation measure.
near=[]
for q in fb['J118'].Pads():
 r=rect(q.GetBoundingBox())
 for t in B.GetTracks():
  if t.GetClass()=='PCB_VIA':rad=p.ToMM(p.Cast_to_PCB_VIA(t).GetWidth(p.F_Cu))/2
  elif t.GetLayer()==p.F_Cu:rad=p.ToMM(t.GetWidth())/2
  else:continue
  aa,bb=xy(t.GetStart()),xy(t.GetEnd());near.append((dist(aa,bb,r)-rad,q.GetNumber(),t.GetNetname(),aa,bb))
near.sort();assert near[0][0]>=.2-1e-8,near[0]
over=[]
for k,f in fb.items():
 if k=='J118' or f.IsFlipped():continue
 q=fb['J118'].GetCourtyard(p.F_CrtYd);z=f.GetCourtyard(p.F_CrtYd)
 if z.IsEmpty():continue
 v=p.SHAPE_POLY_SET();v.BooleanIntersection(q,z)
 if v.Area()>1e4:over.append((k,v.Area()/1e12))
assert not over,over
P=json.loads((R/'parts.json').read_text());pm={a['ref']:a for a in P}
for r,f in fb.items():
 a=pm[r];assert a['value']==f.GetValue() and max(abs(x-y)for x,y in zip((a['x'],a['y']),xy(f.GetPosition())))<1e-6 and a['angle']==f.GetOrientationDegrees()
 assert {q.GetNumber():q.GetNetname() for q in f.Pads()if q.GetNetname()}==a['pins']
expected={(a['ref'],k):v for a in P for k,v in a['pins'].items()};a=(R/'DOCK-CENTRAL-CONNECTORS-A15.net').read_text().split('\n\t(nets',1)[1];actual={}
for block in re.split(r'\n\t\t\(net\n',a)[1:]:
 n=re.search(r'\(name "([^"]+)"\)',block)[1].lstrip('/')
 for k in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)',block):actual[k]=n
assert {k:v for k,v in actual.items()if not v.startswith('unconnected-')}==expected
drc=json.loads((R/'drc.json').read_text());assert not drc['violations']
out=dict(footprints=len(fb),old_footprint_UUIDs_all_exact=True,old_pad_UUIDs_numbers_net_all_exact=True,pads=sum(len(f.Pads())for f in fb.values()),schematic_all_netlist_endpoints=len(actual),schematic_assigned_endpoints=len(expected),old_copper_UUID_net_geometry_exact=len(new),zones=len(B.Zones()),outline_exact=True,all_DNP=True,all_assigned_physical_pad_clusters_exact=True,J118_old=fpinfo(fa['J118']),J118_new=fpinfo(fb['J118']),J118_old_pads=pads(fa['J118']),J118_new_pads=pads(fb['J118']),J118_new_native_library_pad_pattern_exact=True,J118_new_courtyard_polygon_overlap_mm2=over,J118_new_minimum_pad_bbox_to_old_copper_edge_clearance_mm=near[0],native_library_footprint_SHA256=hashlib.sha256((lib/(name+'.kicad_mod')).read_bytes()).hexdigest(),physical_drc_violations=len(drc['violations']),global_unconnected=len(drc['unconnected_items']),J118_J119_signal_pads_all_single=True)
(R/'validation.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,indent=2))
