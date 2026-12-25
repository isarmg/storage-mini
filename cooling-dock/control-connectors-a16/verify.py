#!/usr/bin/python3
import pcbnew as p,pathlib,json,re,math,hashlib,sys
R=pathlib.Path(__file__).resolve().parent;D=R.parent
sys.path.insert(0,str(D/'control-connectors-a15'))
from search import dist,rect,xy,gap
A=p.LoadBoard(str(D/'control-connectors-a15/DOCK-CENTRAL-CONNECTORS-A15.kicad_pcb'));B=p.LoadBoard(str(R/'DOCK-CENTRAL-CONNECTORS-A16.kicad_pcb'));A.BuildConnectivity();B.BuildConnectivity()
FA={f.GetReference():f for f in A.GetFootprints()};FB={f.GetReference():f for f in B.GetFootprints()};assert FA.keys()==FB.keys() and len(FA)==290
def uid(q):return q.m_Uuid.AsString()
def pads(f):return {uid(q):(q.GetNumber(),q.GetNetname(),xy(q.GetPosition()),xy(q.GetSize()),xy(q.GetDrillSize()),q.GetShape(),q.GetAttribute(),tuple(q.GetLayerSet().Seq()))for q in f.Pads()}
def fp(f):return (f.GetValue(),str(f.GetFPID().GetLibItemName()),xy(f.GetPosition()),f.GetOrientationDegrees(),f.GetAttributes())
for r,f in FA.items():
 g=FB[r];assert uid(f)==uid(g)and f.GetAttributes()&p.FP_DNP and g.GetAttributes()&p.FP_DNP
 old,new=pads(f),pads(g);assert old.keys()==new.keys()
 for k,a in old.items():
  b=new[k];assert a[:2]==b[:2] and a[4:]==b[4:]
  if r!='C513':assert a==b
 if r!='C513':assert fp(f)==fp(g),(r,fp(f),fp(g))
assert fp(FA['C513'])[2:4]==((18.75,3.75),0)
assert fp(FB['C513'])[2:4]==((18.05,2.4),-90)
def item(t):
 v=(t.GetClass(),t.GetNetname(),t.GetLayerName(),xy(t.GetStart()),xy(t.GetEnd()))
 if t.GetClass()=='PCB_VIA':
  q=p.Cast_to_PCB_VIA(t);return v+(q.GetWidth(p.F_Cu),q.GetDrillValue(),q.TopLayer(),q.BottomLayer())
 return v+(t.GetWidth(),)
old={uid(t):item(t)for t in A.GetTracks()};new={uid(t):item(t)for t in B.GetTracks()};assert old==new and len(new)==803 and not B.Zones()
def outline(b):return sorted((uid(v),v.GetShape(),xy(v.GetStart()),xy(v.GetEnd()))for v in b.GetDrawings())
assert outline(A)==outline(B)
def clusters(b,ff):
 c=b.GetConnectivity();return {uid(q):sorted(set(uid(i)for i in c.GetConnectedItems(q)if isinstance(i,p.PAD)))for f in ff.values()for q in f.Pads()if q.GetNetname()}
assert clusters(A,FA)==clusters(B,FB)
C=B.GetConnectivity();assert all([uid(i)for i in C.GetConnectedItems(q)if isinstance(i,p.PAD)]==[uid(q)]for q in FB['C513'].Pads())
def high(n):return n in {'GATE_COMMON_SOURCE','GATE_MON_ISO5','GATE_MON_ISO_OK','GATE_MON_VLOW_REF','GATE_MON_VACTIVE_REF','HGATE_MON_DIV','DGATE_MON_DIV','GATE_GATE_Q1','GATE_GATE_Q2','GATE_DGATE','GATE_HGATE','GATE_VS_OR','GATE_VCAP','GATE_CONVERTER_VBUS_ISOLATED','GATE_PORT_VBUS_ISOLATED','GATE_OV_SPLIT','GATE_OV_BROAD','GATE_DISCH_DRAIN','GATE_DSEG1','GATE_DSEG2','GATE_DSEG3','PORT_SAFE0_DIV','48V_RAW','BAT_48V_GUARDED','VBUS_RAW','PPHV_ISOLATED','CTRL_HOST_COM','CTRL_HOST_NO','CTRL_COMP_COM','CTRL_COMP_NO'}or 'FLOAT'in n or '48V'in n or 'VBUS'in n
def assess(board,F):
 f=F['C513'];c=f.GetCourtyard(p.F_CrtYd);r=rect(c.BBox());a=[];b=[];h=[];coppers=[];cross=[]
 for g in F.values():
  if g.GetReference()=='C513':continue
  gr=g.GetCourtyard(p.B_CrtYd if g.IsFlipped()else p.F_CrtYd)
  if any(high(q.GetNetname())for q in g.Pads()):b.append((gap(r,rect(gr.BBox())),g.GetReference()))
  for q in g.Pads():
   if high(q.GetNetname()):
    for m in f.Pads():a.append((gap(rect(q.GetBoundingBox()),rect(m.GetBoundingBox())),m.GetNumber(),g.GetReference(),q.GetNumber(),q.GetNetname()))
  if not g.IsFlipped()and not gr.IsEmpty():
   inter=p.SHAPE_POLY_SET();inter.BooleanIntersection(c,gr)
   if inter.Area()>1e4:cross.append((g.GetReference(),inter.Area()/1e12))
 for t in board.GetTracks():
  rad=p.ToMM(p.Cast_to_PCB_VIA(t).GetWidth(p.F_Cu) if t.GetClass()=='PCB_VIA' else t.GetWidth())/2
  for q in f.Pads():
   z=dist(xy(t.GetStart()),xy(t.GetEnd()),rect(q.GetBoundingBox()))-rad
   if high(t.GetNetname()):h.append((z,t.GetNetname(),t.GetLayerName()))
   if t.GetClass()=='PCB_VIA'or t.GetLayer()==p.F_Cu:coppers.append((z,q.GetNumber(),t.GetNetname(),t.GetLayerName()))
 def pin(r,k):return next(q for q in F[r].Pads()if q.GetNumber()==k)
 return dict(high_pad_count=len(a)//2,high_body_count=len(b),min_high_pad=min(a),min_high_body=min(b),high_tracks_count=len(h)//2,min_high_track=min(h)if h else None,minimum_pad_to_F_copper=min(coppers),actual_courtyard_intersections=cross,decoupling_pin16_to_C513_1_center_distance_mm=math.dist(xy(pin('U507','16').GetPosition()),xy(pin('C513','1').GetPosition())),pin15_to_C513_2_center_distance_mm=math.dist(xy(pin('U507','15').GetPosition()),xy(pin('C513','2').GetPosition())))
oa=assess(A,FA);na=assess(B,FB)
for k in ['min_high_pad','min_high_body']:assert na[k][0]>=oa[k][0]-1e-8,(k,oa[k],na[k])
if oa['min_high_track'] is not None:assert na['min_high_track'][0]>=oa['min_high_track'][0]-1e-8
assert na['minimum_pad_to_F_copper'][0]>=.2-1e-8 and not na['actual_courtyard_intersections']
P=json.loads((R/'parts.json').read_text());pm={a['ref']:a for a in P};expected={}
for r,f in FB.items():
 a=pm[r];assert a['value']==f.GetValue() and max(abs(x-y)for x,y in zip((a['x'],a['y']),xy(f.GetPosition())))<1e-6 and a['angle']==f.GetOrientationDegrees()
 assert {q.GetNumber():q.GetNetname()for q in f.Pads()if q.GetNetname()}==a['pins']
 expected.update({(r,k):v for k,v in a['pins'].items()})
s=(R/'DOCK-CENTRAL-CONNECTORS-A16.net').read_text().split('\n\t(nets',1)[1];actual={}
for block in re.split(r'\n\t\t\(net\n',s)[1:]:
 n=re.search(r'\(name "([^"]+)"\)',block)[1].lstrip('/')
 for k in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)',block):actual[k]=n
assert {k:v for k,v in actual.items()if not v.startswith('unconnected-')}==expected
drc=json.loads((R/'drc.json').read_text());assert not drc['violations']
out=dict(footprints=len(FB),pads=sum(len(f.Pads())for f in FB.values()),all_DNP=True,old_footprint_pad_UUIDs_and_assigned_clusters_exact=True,old_copper_UUID_geometry_net_exact=len(old),zones=len(B.Zones()),outline_exact=True,unchanged_other_footprints=289,C513_old=fp(FA['C513']),C513_new=fp(FB['C513']),original_C513_pads=pads(FA['C513']),new_C513_pads=pads(FB['C513']),original=oa,revised=na,schematic_endpoints=len(actual),assigned_endpoints=len(expected),physical_drc_violations=len(drc['violations']),global_unconnected=len(drc['unconnected_items']))
(R/'validation.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,indent=2))
