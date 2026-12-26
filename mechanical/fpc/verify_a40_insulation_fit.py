"""A40: real shell and unchanged thermal-stack collision check, nominal battery-only Z boundary."""
import pathlib,hashlib,json,zipfile,tempfile
import cadquery as cq
R=pathlib.Path(__file__).resolve().parents[2];H=R/'electrical/mainboard'
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
N='unified-copper-frames-full-stack.step';S=R/'mechanical/enclosure/P7/SM128-A24-flush-inward-fit-study.step'
assert sha(S)=='34c309b5cd0dacdd60dc4ef716f17e9652982f366cb75511cd9d1c4ea011c527'
with tempfile.TemporaryDirectory(prefix='a40-fit-') as td:
 with zipfile.ZipFile(R/'mechanical/fpc/unified-bridge/unified-bridge-CAD.zip') as z:
  f=pathlib.Path(td)/N;f.write_bytes(z.read(N))
 assert sha(f)=='e82a2a69ce2dbd0f5a9ac98a8a118a49e6b3a26554d11d430ed1ed4ea231fa90'
 asm=cq.Assembly.importStep(str(f));shell=cq.importers.importStep(str(S)).solids().vals()[0]
 solids={'P7_shell_full':shell}
 for k,v in asm.objects.items():
  if k.startswith(('unified_copper_frame','VC_nominal','PCM_bay','data_FPC','power_vertical','carrier_')) and v.obj is not None:solids[k]=v.obj.moved(v.loc)
 assert len(solids)==25
 objects={k:v.obj.moved(v.loc) for k,v in asm.objects.items() if v.obj is not None}
 assert 'P7_mainboard_substrate' in objects and not any('battery' in k.lower() or 'mylar' in k.lower() or 'cell' in k.lower() for k in objects)
 def bnd(x):
  q=x.BoundingBox();return [round(getattr(q,i),6) for i in ('xmin','xmax','ymin','ymax','zmin','zmax')]
 sub=bnd(objects['P7_mainboard_substrate']);vc=bnd(objects['VC_nominal_1'])
 assert sub[-2:]==[23.5,25.1] and vc[-2:]==[30,32]
 # Z21 battery envelope upper limit and Z21-22 isolation are from formal mechanical README, not actual cell solids.
 # Conservative XY courtyard 4.19×3.49 bounds contain DBV lead and nominal body; 1.45 mm package max from TI DBV0006A.
 xys={'U44':[-28.5,20.5],'U45':[-23,20.5],'U46':[-17.5,20.5]};old={'U44':[-24,35],'U45':[-18.5,35],'U46':[-13,35]}
 def test(x,y,z):
  q=cq.Solid.makeBox(4.19,3.49,1.45,cq.Vector(x-4.19/2,y-3.49/2,z));qb=q.BoundingBox()
  hits={}
  for k,v in solids.items():
   b=v.BoundingBox()
   if all(getattr(qb,i+'max')>=getattr(b,i+'min') and getattr(b,i+'max')>=getattr(qb,i+'min') for i in 'xyz'):hits[k]=round(q.intersect(v).Volume(),8)
  assert not any(hits.values()),hits
  return hits
 result={}
 for r,xy in xys.items():
  result[r]={'old_xy_mm':old[r],'new_xy_mm':xy,'prior_rear_package_z_span_mm':[22.05,23.5],'prior_nominal_battery_gap_mm':1.05,'prior_above_isolation_top_mm':.05,'new_front_package_z_span_mm':[25.1,26.55],'new_VC_clearance_mm':3.45,'rear_exact_intersections_mm3':test(*old[r],22.05),'front_exact_intersections_mm3':test(*xy,25.1)}
 out={'source_stack_sha256':sha(f),'source_shell_sha256':sha(S),'named_assembly_objects_with_geometry':len(objects),'tested_mechanical_objects':len(solids),'source_stack_contains_battery_or_mylar_geometry':False,'source_substrate_bbox_mm':sub,'source_VC1_bbox_mm':vc,'nominal_battery_z_mm':[2,21],'nominal_separation_reserved_z_mm':[21,22],'tested_body_conservative_mm':[4.19,3.49,1.45],'moved':result,'actual_pack_or_insulation_qualified':False}
 print(json.dumps(out,indent=2))
