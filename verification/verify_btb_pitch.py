"""Verify exact A26 -> shared BTB pitch revision from actual KiCad PCB geometry.
Usage: /usr/bin/python3 verification/verify_btb_pitch.py old_host old_disk host_drc disk_drc
"""
from pathlib import Path
import sys,hashlib,math,json,collections as C
import pcbnew as p
R=Path(__file__).resolve().parents[1]
D=json.loads((R/'design.json').read_text()); pitch=D['shared_mainboard']['storage_data_btb_center_pitch_mm']
assert D['alternative_drive_boards']['m2']['three_data_btb_alternative_population']['center_pitch_mm']==pitch

def xy(v):return tuple(round(p.ToMM(x)-75,6) for x in v)
def rect(q):return tuple(round(p.ToMM(x)-75,6) for x in (q.GetLeft(),q.GetTop(),q.GetRight(),q.GetBottom()))
def edge(b):
 out=[]
 for q in b.GetDrawings():
  if q.GetLayer()!=p.Edge_Cuts:continue
  t=q.GetShape();a=[xy(q.GetStart()),xy(q.GetEnd())]
  if t==p.SHAPE_T_BEZIER:a=[a[0],xy(q.GetBezierC1()),xy(q.GetBezierC2()),a[-1]];k='bezier'
  elif t==p.SHAPE_T_ARC:a=[a[0],xy(q.GetArcMid()),a[-1]];k='arc'
  elif t==p.SHAPE_T_SEGMENT:k='line'
  else:raise ValueError(t)
  out.append([k,a])
 return out

def track(t):
 if isinstance(t,p.PCB_VIA):return ('via',xy(t.GetPosition()),tuple(t.GetWidth(l) for l in (p.F_Cu,p.In1_Cu,p.In2_Cu,p.In3_Cu,p.In4_Cu,p.B_Cu)),t.GetDrillValue(),t.TopLayer(),t.BottomLayer(),t.GetNetname())
 return ('track',tuple(sorted((xy(t.GetStart()),xy(t.GetEnd())))),t.GetWidth(),t.GetLayer(),t.GetNetname())

def outline(b):
 s=p.SHAPE_POLY_SET();assert b.GetBoardPolygonOutlines(s,False) and s.OutlineCount()==1
 c=s.COutline(0);return [xy(c.CPoint(i)) for i in range(c.PointCount())]

def segdist(q,a,b):
 dx=b[0]-a[0];dy=b[1]-a[1];vv=dx*dx+dy*dy
 if not vv:return math.dist(q,a)
 t=max(0,min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/vv));return math.hypot(q[0]-a[0]-t*dx,q[1]-a[1]-t*dy)

def clearance(rectangle,loop):
 x,y,X,Y=rectangle;corners=[(x,y),(X,y),(X,Y),(x,Y)]
 return min(min(segdist(q,a,b) for a,b in zip(loop,loop[1:]+loop[:1])) for q in corners)

def pad(q,f,relative):
 z=tuple(q.GetPosition()-f.GetPosition()) if relative else tuple(q.GetPosition());return (q.GetNumber(),z,tuple(q.GetSize()),tuple(q.GetDrillSize()),q.GetShape(),q.GetAttribute(),q.GetNetname(),q.GetLayerSet().FmtBin())

def zones(b):
 return sorted((z.GetNetname(),z.GetLayer(),z.GetFilledPolysList(z.GetLayer()).Area()) for z in b.Zones())

def one(old,new,drc,loc,y):
 o=p.LoadBoard(str(old));b=p.LoadBoard(str(new));of={f.GetReference():f for f in o.GetFootprints()};nf={f.GetReference():f for f in b.GetFootprints()}
 assert set(of)==set(nf) and edge(o)==edge(b) and C.Counter(map(track,o.GetTracks()))==C.Counter(map(track,b.GetTracks()))
 assert zones(o)==zones(b), 'filled plane areas changed unexpectedly'
 for ref,f in nf.items():
  a=of[ref];assert f.GetOrientationDegrees()==a.GetOrientationDegrees() and f.GetLayer()==a.GetLayer() and f.GetAttributes()==a.GetAttributes()
  if ref not in loc:assert f.GetPosition()==a.GetPosition() and sorted(pad(q,f,False) for q in f.Pads())==sorted(pad(q,a,False) for q in a.Pads()),ref
  else:
   assert xy(f.GetPosition())==(loc[ref],y) and f.GetPadCount()==120 and all(not q.GetNetname() for q in f.Pads())
   assert sorted(pad(q,f,True) for q in f.Pads())==sorted(pad(q,a,True) for q in a.Pads()),ref
 d=json.loads(Path(drc).read_text());assert not d['violations'] and not d['unconnected_items']
 loop=outline(b);fit=[]
 for ref,x in loc.items():
  f=nf[ref];body=(x-13.3,y-1.6,x+13.3,y+1.6);fit.append({'ref':ref,'center_mm':[x,y],'body_to_flattened_PCB_edge_mm':clearance(body,loop),'pad_bbox_to_flattened_PCB_edge_min_mm':min(clearance(rect(q.GetBoundingBox()),loop) for q in f.Pads())})
 assert all(q['body_to_flattened_PCB_edge_mm']>0 and q['pad_bbox_to_flattened_PCB_edge_min_mm']>0 for q in fit)
 return b,nf,{'old_sha256':hashlib.sha256(Path(old).read_bytes()).hexdigest(),'new_sha256':hashlib.sha256(Path(new).read_bytes()).hexdigest(),'footprints':len(nf),'retained_non_BTB_footprints':len(nf)-len(loc),'retained_copper_objects':len(b.GetTracks()),'native_edges_exact':True,'filled_zone_areas_exact':True,'DNP_flags_exact':True,'pin_geometry_exact':True,'drc_violations':len(d['violations']),'drc_assigned_unconnected':len(d['unconnected_items']),'BTB_fit':fit}

host,fh,h=one(sys.argv[1],R/'electrical/mainboard/SM128-mainboard.kicad_pcb',sys.argv[3],{'J1':-pitch,'J8':0,'J2':pitch},-55.)
disk,fd,d=one(sys.argv[2],R/'storage/pcb/SM128-M2.kicad_pcb',sys.argv[4],{'J10':-pitch,'J12':0,'J13':pitch},-55.5)
for a,b in [('J1','J10'),('J8','J12'),('J2','J13')]:
 assert xy(fh[a].GetPosition())[0]==xy(fd[b].GetPosition())[0]
 def signal(f):return sorted((q.GetNumber(),tuple(q.GetPosition()-f.GetPosition()),tuple(q.GetSize()),q.GetShape()) for q in f.Pads())
 assert signal(fh[a])==signal(fd[b])
geom=json.loads((R/'storage/pcb/m2-a25-native-geometry.json').read_text())
for r,f in fd.items():
 q=geom['components'][r];q['center']=xy(f.GetPosition());q['bbox']=rect(f.GetBoundingBox(False,False));q['orientation']=f.GetOrientationDegrees()
assert json.loads(json.dumps(geom))['native_edges']==json.loads(json.dumps(edge(disk)))
(R/'storage/pcb/m2-btb30-native-geometry.json').write_text(json.dumps(geom,indent=2,sort_keys=True)+'\n')
print(json.dumps({'center_pitch_mm':pitch,'physical_body_gap_mm':pitch-26.6,'courtyard_nominal_gap_mm':pitch-27.6,'host':h,'disk':d,'matched_pin_geometry':True,'board_model_qualified_for_powerup':False},indent=2))
