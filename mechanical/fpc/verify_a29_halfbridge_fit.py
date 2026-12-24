"""Current unified frame STEP plus shell nominal rear bypass fit; no CAD changes."""
from pathlib import Path
import hashlib,json,zipfile,tempfile
import cadquery as cq
R=Path(__file__).resolve().parents[2]
H=R/'mechanical/fpc/unified-bridge'
N='unified-copper-frames-full-stack.step'
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
expected={name:dig for dig,name in (line.split() for line in (H/'STEP-SHA256SUMS').read_text().splitlines())}
with tempfile.TemporaryDirectory(prefix='a29-fit-') as td:
 with zipfile.ZipFile(H/'unified-bridge-CAD.zip') as z:
  assert z.testzip() is None
  f=Path(td)/N;f.write_bytes(z.read(N))
 assert sha(f)==expected[N]
 a=cq.Assembly.importStep(str(f))
 meta=json.loads((R/'electrical/mainboard/placement.json').read_text())
 c=next(x for x in meta['components'] if x['ref']=='C503')
 # Vendor length 1.6±0.2, width 0.8±0.1, thickness 0.8±0.1;
 # reserve 0.95mm including nominal assembly allowance.
 x,y=c['x'],c['y'];h=.95;w=.9;d=1.8
 z=meta['board_top_z_candidate_mm']-meta['pcb_thickness_mm'];q=cq.Solid.makeBox(w,d,h,cq.Vector(x-w/2,y-d/2,z-h))
 shellfile=R/'mechanical/enclosure/P7/SM128-A24-flush-inward-fit-study.step'
 shell=cq.importers.importStep(str(shellfile)).solids().vals()[0]
 solids={'P7_shell_full':shell}
 for k,o in a.objects.items():
  if k.startswith(('unified_copper_frame','VC_nominal','PCM_bay','data_FPC','power_vertical','carrier_')) and o.obj is not None:
   solids[k]=o.obj.moved(o.loc)
 overlaps={k:round(q.intersect(s).Volume(),8) for k,s in solids.items()}
 gaps={k:round(q.distance(s),6) for k,s in solids.items()}
 assert not any(overlaps.values())
 assert len(solids)>=15 and abs(z-h-22-.55)<1e-6
 print(json.dumps(dict(status='actual_current_unified_STEP_and_shell_fit; battery plane nominal only',unified_stack_sha256=expected[N],shell_sha256=sha(shellfile),part='C503',center_mm=[x,y],max_XY_conservative_Z_mm=[w,d,h],z_span_mm=[round(z-h,6),round(z,6)],nominal_clearance_to_battery_plane_mm=round(z-h-22,6),all_overlaps_mm3=overlaps,all_gaps_mm=gaps,actual_power_connector_tail_not_qualified=True),indent=2))
