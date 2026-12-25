"""Actual unchanged unified frame and shell STEP nominal collision/gap checks."""
from pathlib import Path
import hashlib,json,zipfile,tempfile
import cadquery as cq
R=Path(__file__).resolve().parents[2];H=R/'mechanical/fpc/unified-bridge';N='unified-copper-frames-full-stack.step'
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
expected={name:dig for dig,name in (line.split() for line in (H/'STEP-SHA256SUMS').read_text().splitlines())}
with tempfile.TemporaryDirectory(prefix='a34-fit-') as td:
 with zipfile.ZipFile(H/'unified-bridge-CAD.zip') as z:
  assert z.testzip() is None
  f=Path(td)/N;f.write_bytes(z.read(N))
 assert sha(f)==expected[N]
 a=cq.Assembly.importStep(str(f))
 meta=json.loads((R/'electrical/mainboard/placement.json').read_text());front=meta['board_top_z_candidate_mm'];back=front-meta['pcb_thickness_mm']
 shellfile=R/'mechanical/enclosure/P7/SM128-A24-flush-inward-fit-study.step'
 shell=cq.importers.importStep(str(shellfile)).solids().vals()[0]
 solids={'P7_shell_full':shell}
 for k,o in a.objects.items():
  if k.startswith(('unified_copper_frame','VC_nominal','PCM_bay','data_FPC','power_vertical','carrier_')) and o.obj is not None:solids[k]=o.obj.moved(o.loc)
 def bbox_intersects(a,b):
  return all(getattr(a,i+'max')>=getattr(b,i+'min') and getattr(b,i+'max')>=getattr(a,i+'min') for i in ('x','y','z'))
 boxes={k:s.BoundingBox() for k,s in solids.items()}
 moved={r['ref'] for r in json.loads((R/'electrical/mainboard/a34-layout-positions.json').read_text()) if (r['x'],r['y'],r['side'],r['rot'])!=(r['old_x'],r['old_y'],r['old_side'],r['old_rot'])}
 parts=[]
 for c in meta['components']:
  if c['ref'] not in moved:continue
  x,y=c['x'],c['y'];h=max(c['h'],.035);w=c['w']+.2;d=c['d']+.2
  z=front if c['side']=='F' else back-h
  q=cq.Solid.makeBox(w,d,h,cq.Vector(x-w/2,y-d/2,z));qb=q.BoundingBox()
  # Exact shape collision for all potentially overlapping bounding boxes; separated boxes mathematically cannot overlap.
  hit={k:round(q.intersect(s).Volume(),8) for k,s in solids.items() if bbox_intersects(qb,boxes[k])}
  assert not any(hit.values()),(c['ref'],hit)
  parts.append(dict(ref=c['ref'],side=c['side'],center=[x,y],conservative_XYZ=[w,d,h],z_span=[z,z+h],nominal_plane_clearance_mm=round((30-z-h) if c['side']=='F' else z-22,6),potential_AABB_overlap_exact_test=hit))
 assert len(parts)==len(moved) and len(solids)>=15
 print(json.dumps(dict(status='actual unchanged STEP plus nominal pack plane, not production tolerance qualification',unified_stack_sha256=expected[N],shell_sha256=sha(shellfile),actual_solids_checked=len(solids),parts=parts,minimum_front_to_VC_nominal_mm=min(x['nominal_plane_clearance_mm'] for x in parts if x['side']=='F'),minimum_rear_to_battery_nominal_mm=min(x['nominal_plane_clearance_mm'] for x in parts if x['side']=='B'),all_actual_SOLID_intersections_zero=True,manufacturing_qualified=False),indent=2))
