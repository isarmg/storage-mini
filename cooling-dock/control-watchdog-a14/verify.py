#!/usr/bin/python3
import pcbnew as p,pathlib,json,math,collections,re
R=pathlib.Path(__file__).resolve().parent
A=p.LoadBoard(str(R.parent/'control-fan-a13/DOCK-CENTRAL-FAN-A13.kicad_pcb'))
B=p.LoadBoard(str(R/'DOCK-CENTRAL-WATCHDOG-A14.kicad_pcb'));B.BuildConnectivity();C=B.GetConnectivity()
def coords(v):return tuple(p.ToMM(i)for i in v)
def allf(b):return {f.GetReference():f for f in b.GetFootprints()}
def padkey(a):return (a.GetParentFootprint().GetReference(),a.GetNumber())
fa,fb=allf(A),allf(B);assert set(fb)==set(fa)
moved={}; changed=[]
for r,f in fa.items():
 g=fb[r];assert f.m_Uuid.AsString()==g.m_Uuid.AsString() and f.GetValue()==g.GetValue()
 assert f.GetAttributes()&p.FP_DNP and g.GetAttributes()&p.FP_DNP
 old={a.m_Uuid.AsString():a for a in f.Pads()};new={a.m_Uuid.AsString():a for a in g.Pads()};assert old.keys()==new.keys()
 for k,a in old.items():
  z=new[k];assert a.GetNumber()==z.GetNumber() and a.GetSize()==z.GetSize()
  if a.GetNetname()!=z.GetNetname():changed.append((r,a.GetNumber(),a.GetNetname(),z.GetNetname()))
 if f.GetPosition()!=g.GetPosition() or f.GetOrientationDegrees()!=g.GetOrientationDegrees():
  moved[r]=[coords(f.GetPosition()),f.GetOrientationDegrees(),coords(g.GetPosition()),g.GetOrientationDegrees()]
assert not changed and set(moved)=={'U104','C106'},(moved,changed)
assert abs(moved['U104'][2][0]-moved['U104'][0][0]-.7)<1e-6 and abs(moved['C106'][2][0]-moved['C106'][0][0]-.5)<1e-6
def outline(b):return sorted((v.m_Uuid.AsString(),v.GetShape(),coords(v.GetStart()),coords(v.GetEnd()))for v in b.GetDrawings())
assert outline(A)==outline(B)
courtyard_areas={}
for label,ff in [('old',fa),('new',fb)]:
 for ref in ('U104','C106'):
  a=ff[ref].GetCourtyard(p.F_CrtYd);overlap=[]
  for k,f in ff.items():
   if k==ref or f.IsFlipped():continue
   b=f.GetCourtyard(p.F_CrtYd)
   if a.IsEmpty() or b.IsEmpty():continue
   out=p.SHAPE_POLY_SET();out.BooleanIntersection(a,b);area=out.Area()/1e12
   if area>1e-8:overlap.append((k,area))
  assert not overlap,(label,ref,overlap)
  courtyard_areas[label+'_'+ref+'_all_actual_polygon_intersections_mm2']=overlap
P=json.loads((R/'parts.json').read_text());pm={v['ref']:v for v in P};assert len(P)==len(fb)
for ref,f in fb.items():
 a=pm[ref];assert max(abs(x-y)for x,y in zip(coords(f.GetPosition()),(a['x'],a['y'])))<1e-6
 assert {q.GetNumber():q.GetNetname() for q in f.Pads() if q.GetNetname()}==a['pins']
assert fb['C601'].IsFlipped() and fb['C601'].GetAttributes()&p.FP_DNP
def item(t):
 z=(t.GetClass(),t.GetNetname(),t.GetLayerName(),coords(t.GetStart()),coords(t.GetEnd()))
 if t.GetClass()=='PCB_VIA':
  v=p.Cast_to_PCB_VIA(t);return z+(v.GetWidth(p.F_Cu),v.GetDrillValue(),v.TopLayer(),v.BottomLayer())
 return z+(t.GetWidth(),)
old={t.m_Uuid.AsString():item(t)for t in A.GetTracks()};new={t.m_Uuid.AsString():item(t)for t in B.GetTracks()};assert all(new[k]==v for k,v in old.items())
added=[t for t in B.GetTracks() if t.m_Uuid.AsString() not in old]
ns=collections.Counter(t.GetNetname()for t in added);assert set(ns)=={'CTRL_3V3','GND','CTRL_WD_OK'} and not B.Zones()
def cluster(ref,num):
 a=next(a for a in fb[ref].Pads()if a.GetNumber()==str(num));return sorted(set(padkey(i)for i in C.GetConnectedItems(a)if isinstance(i,p.PAD)))
expected={
 'J102.1':sorted([('J101','1'),('J102','1'),('C101','1'),('C102','1'),('C103','1'),('U101','4'),('U101','5'),('U101','6'),('R113','1'),('R114','1'),('R111','1'),('R112','1'),('J109','1'),('J110','1'),('J111','1'),('J107','1'),('R107','1'),('R108','1'),('J108','1'),('R109','1'),('R110','1'),('R104','1'),('R105','1'),('R106','1'),('U104','1'),('U104','3'),('U104','6'),('U104','10'),('C106','1'),('R121','1')]),
 'J102.2':[('J102','2'),('U101','35')],'J102.3':[('J102','3'),('U101','36')],
 'J102.4':sorted([('J101','2'),('J102','4'),('C101','2'),('C102','2'),('C103','2'),('U101','7'),('U101','49'),('C104','2'),('C105','2'),('C601','2'),('J103','2'),('J104','2'),('J109','4'),('J110','4'),('J111','4'),('J107','4'),('J108','4'),('J115','3'),('J116','3'),('J117','3'),('Q101','2'),('Q102','2'),('Q103','2'),('R101','2'),('R102','2'),('R103','2'),('U104','5'),('U104','11'),('C106','2')]),
 'J103.1':sorted([('J103','1'),('R113','2'),('C104','1'),('U101','11')]),
 'J104.1':sorted([('J104','1'),('R114','2'),('C105','1'),('U101','12')]),
 'U101.10':sorted([('U101','10'),('C601','1')]),
 'J109.2':sorted([('J109','2'),('J110','2'),('J111','2'),('R111','2'),('U101','24')]),
 'J109.3':sorted([('J109','3'),('J110','3'),('J111','3'),('R112','2'),('U101','23')]), 'J107.2':sorted([('J107','2'),('U101','19'),('R107','2')]), 'J107.3':sorted([('J107','3'),('U101','20'),('R108','2')]), 'J108.2':sorted([('J108','2'),('U101','48'),('R109','2')]), 'J108.3':sorted([('J108','3'),('U101','47'),('R110','2')])}
for i,(j,q,r,t,mp,mt)in enumerate([('J115','Q101','R101','R104','28','25'),('J116','Q102','R102','R105','30','26'),('J117','Q103','R103','R106','31','27')],1):
 expected[j+'.1']=sorted([(j,'1'),(q,'3')])
 expected[j+'.2']=sorted([(j,'2'),(t,'2')])
 expected[q+'.1']=sorted([(q,'1'),(r,'1')])
 # The original MCU function endpoints have no physical copper attached in A13.
 assert cluster('U101',mp)==[('U101',mp)] and cluster('U101',mt)==[('U101',mt)],(mp,mt)
expected['U104.8']=sorted([('U104','8'),('R121','2')])
for r,k in [('U104','7'),('U104','4'),('J118','2'),('J118','3'),('U101','15'),('U101','16'),('U105','3'),('U305','3')]:
 assert cluster(r,k)==[(r,k)],(r,k,cluster(r,k))
got={k:cluster(*k.split('.'))for k in expected};assert got==expected,(got,expected)
# Actual schematic netlist end-to-end equality with the assigned native PCB pads.
expected_n={(a['ref'],k):v for a in P for k,v in a['pins'].items()}
a=(R/'DOCK-CENTRAL-WATCHDOG-A14.net').read_text().split('\n\t(nets',1)[1];schematic={}
for block in re.split(r'\n\t\t\(net\n',a)[1:]:
 n=re.search(r'\(name "([^"]+)"\)',block)[1].lstrip('/')
 for k in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)',block):schematic[k]=n
assert all(schematic.get(k)==v for k,v in expected_n.items())
assert {k:v for k,v in schematic.items() if not v.startswith('unconnected-')}==expected_n
def ptseg(q,a,b):
 dx,dy=b[0]-a[0],b[1]-a[1];t=max(0,min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/(dx*dx+dy*dy)))if a!=b else 0
 return math.hypot(q[0]-a[0]-t*dx,q[1]-a[1]-t*dy)
def inrect(q,rect):return rect[0]<=q[0]<=rect[2] and rect[1]<=q[1]<=rect[3]
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def inter(a,b,c,d):
 return max(min(a[0],b[0]),min(c[0],d[0]))<=min(max(a[0],b[0]),max(c[0],d[0])) and max(min(a[1],b[1]),min(c[1],d[1]))<=min(max(a[1],b[1]),max(c[1],d[1])) and cross(a,b,c)*cross(a,b,d)<=0 and cross(c,d,a)*cross(c,d,b)<=0
def dist(a,b,r):
 if inrect(a,r)or inrect(b,r):return 0
 q=[(r[0],r[1]),(r[2],r[1]),(r[2],r[3]),(r[0],r[3])]
 ans=1e6
 for c,d in zip(q,q[1:]+q[:1]):
  if inter(a,b,c,d):return 0
  ans=min(ans,ptseg(c,a,b),ptseg(d,a,b),ptseg(a,c,d),ptseg(b,c,d))
 return ans
def is_high(n):
 return n in {'GATE_COMMON_SOURCE','GATE_MON_ISO5','GATE_MON_ISO_OK','GATE_MON_VLOW_REF','GATE_MON_VACTIVE_REF','HGATE_MON_DIV','DGATE_MON_DIV','GATE_GATE_Q1','GATE_GATE_Q2','GATE_DGATE','GATE_HGATE','GATE_VS_OR','GATE_VCAP','GATE_CONVERTER_VBUS_ISOLATED','GATE_PORT_VBUS_ISOLATED','GATE_OV_SPLIT','GATE_OV_BROAD','GATE_DISCH_DRAIN','GATE_DSEG1','GATE_DSEG2','GATE_DSEG3','PORT_SAFE0_DIV','48V_RAW','BAT_48V_GUARDED','VBUS_RAW','PPHV_ISOLATED'} or 'FLOAT' in n
hp=[]
for f in B.GetFootprints():
 for a in f.Pads():
  if is_high(a.GetNetname()):
   box=a.GetBoundingBox();rect=tuple(p.ToMM(i)for i in (box.GetX(),box.GetY(),box.GetRight(),box.GetBottom()))
   hp.append((f.GetReference(),a.GetNumber(),a.GetNetname(),rect))
near=[]
for t in added:
 a,b=coords(t.GetStart()),coords(t.GetEnd());radius=p.ToMM(p.Cast_to_PCB_VIA(t).GetWidth(p.F_Cu) if t.GetClass()=='PCB_VIA' else t.GetWidth())/2
 for f,k,n,r in hp:
  near.append((dist(a,b,r)-radius,t.GetNetname(),t.GetLayerName(),a,b,f,k,n))
# Expanded full-body courtyard projection screen for every implicated domain.
hbody=[]
for f in B.GetFootprints():
 if any(is_high(a.GetNetname()) or '48V' in a.GetNetname() or 'VBUS' in a.GetNetname() or a.GetNetname()in {'CTRL_HOST_COM','CTRL_HOST_NO','CTRL_COMP_COM','CTRL_COMP_NO'}for a in f.Pads()):
  box=f.GetCourtyard(p.B_CrtYd if f.IsFlipped()else p.F_CrtYd).BBox();r=tuple(p.ToMM(q)for q in(box.GetX(),box.GetY(),box.GetRight(),box.GetBottom()));hbody.append((f.GetReference(),r))
bnear=[]
for t in added:
 a,b=coords(t.GetStart()),coords(t.GetEnd());rad=p.ToMM(p.Cast_to_PCB_VIA(t).GetWidth(p.F_Cu)if t.GetClass()=='PCB_VIA'else t.GetWidth())/2
 for ref,r in hbody:bnear.append((dist(a,b,r)-rad,t.GetNetname(),a,b,ref))
bnear.sort();assert bnear[0][0]>=1,bnear[0]
near.sort();print('closest new copper to floating/high projected pad',near[:5],flush=True);assert near[0][0]>=1,near[0]
# All new via annuli must remain outside every existing pad bounding rectangle.
nearest=[]
for t in added:
 if t.GetClass()!='PCB_VIA':continue
 v=p.Cast_to_PCB_VIA(t);q=coords(v.GetStart());rad=p.ToMM(v.GetWidth(p.F_Cu))/2
 for f in B.GetFootprints():
  for pad in f.Pads():
   if not(pad.IsOnLayer(p.F_Cu)or pad.IsOnLayer(p.B_Cu)):continue
   box=pad.GetBoundingBox();r=tuple(p.ToMM(i)for i in(box.GetX(),box.GetY(),box.GetRight(),box.GetBottom()))
   nearest.append((dist(q,q,r)-rad,t.GetNetname(),q,f.GetReference(),pad.GetNumber(),pad.GetNetname()))
nearest.sort();assert nearest[0][0]>0,nearest[0]
lengths=collections.Counter()
for t in added:
 if t.GetClass()=='PCB_TRACK':lengths[t.GetNetname()]+=p.ToMM(t.GetLength())
drc=json.loads((R/'drc.json').read_text());assert not drc['violations']
result=dict(footprints=len(fb),pads=sum(len(f.Pads())for f in fb.values()),old_footprints_preserved=len(fa),old_assigned_pad_net_changes=changed,old_copper_uuid_geometry_net_exact=len(old),moved=moved,actual_moved_courtyard_polygon_intersections=courtyard_areas,outline_exact=True,all_DNP=True,added_tracks=sum(t.GetClass()=='PCB_TRACK'for t in added),added_vias=sum(t.GetClass()=='PCB_VIA'for t in added),total_copper_objects=len(new),zones=len(B.Zones()),added_copper_object_counts_by_net=dict(ns),native_connected_groups=got,schematic_exact_assigned_endpoints=len(expected_n),physical_drc_violations=len(drc['violations']),global_unconnected=len(drc['unconnected_items']),minimum_new_projected_high_pad_edge_clearance_mm=near[0],full_high_domain_courtyard_count=len(hbody),minimum_new_projected_high_courtyard_edge_clearance_mm=bnear[0],high_pad_projected_screen_count=len(hp),minimum_new_via_pad_bbox_edge_clearance_mm=nearest[0],new_trace_length_mm=dict(lengths))
(R/'validation.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,indent=2))
