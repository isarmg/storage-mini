"""Check changed mainboard body envelopes against actual current BTB30 STEP geometries.
Usage: python verify_a27_master_fit.py [BTB30 base repo] [A27 placement.json]
The optional base argument lets an independent A27 candidate be validated against
the newer approved connector pitch without changing either PCB before merging.
"""
from pathlib import Path
import hashlib,sys,json,zipfile,tempfile
import cadquery as cq
R=Path(__file__).resolve().parents[2]
base=Path(sys.argv[1]) if len(sys.argv)>1 else R
mp=Path(sys.argv[2]) if len(sys.argv)>2 else R/'electrical/mainboard/placement.json'
H=base/'mechanical/fpc'
a=H/'BTB30-122-VC-three-bridge-stack.step';b=H/'BTB30-front-power-corridors-partial.step'
# Published BTB30 CAD is stored losslessly as a ZIP, not duplicated raw in main.
extract_tmp=None
if not (a.exists() and b.exists()):
    extract_tmp=tempfile.TemporaryDirectory(prefix='btb30-fit-')
    with zipfile.ZipFile(H/'BTB30-CAD.zip') as z:
        assert z.testzip() is None
        for f in (a,b): (Path(extract_tmp.name)/f.name).write_bytes(z.read(f.name))
    a,b=Path(extract_tmp.name)/a.name,Path(extract_tmp.name)/b.name
expected={name:dig for dig,name in (line.split() for line in (H/'BTB30-STEP-SHA256SUMS').read_text().splitlines())}
for f in (a,b):assert hashlib.sha256(f.read_bytes()).hexdigest()==expected[f.name]
shellp=base/'mechanical/enclosure/P7/SM128-A24-flush-inward-fit-study.step'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def shape(obj):return obj.obj.moved(obj.loc)
stack=cq.Assembly.importStep(str(a));power=cq.Assembly.importStep(str(b))
shell=cq.importers.importStep(str(shellp)).solids().vals()[0]
solids={'P7_shell_full':shell}
for k,o in stack.objects.items():
 if k.startswith(('VC_nominal_','data_FPC_','copper_independent_bridge_','carrier_')) and o.obj is not None:solids[k]=shape(o)
for k,o in power.objects.items():
 if k.startswith('power_vertical_and_bends_only_') and o.obj is not None:solids[k]=shape(o)
meta=json.loads(mp.read_text());z=meta['board_top_z_candidate_mm'];t=meta['pcb_thickness_mm']
rs=[];changed={'L5','R206','C89','C91','C92','R501','R502'}
for c in meta['components']:
 if c['ref'] not in changed:continue
 x,y,w,d,h=[c[k] for k in ('x','y','w','d','h')];z0=z if c['side']=='F' else z-t-h
 q=cq.Solid.makeBox(w,d,h,cq.Vector(x-w/2,y-d/2,z0));assert q.isValid()
 overlaps={k:round(q.intersect(s).Volume(),8) for k,s in solids.items()}
 gaps={k:round(q.distance(s),6) for k,s in solids.items()}
 assert not any(overlaps.values()),(c['ref'],overlaps)
 rs.append(dict(ref=c['ref'],side=c['side'],center_mm=[x,y],body_max_or_nominal_envelope_mm=[w,d,h],z_span_mm=[z0,z0+h],
     VC_plane_or_battery_nominal_clearance_mm=round(30-(z0+h) if c['side']=='F' else z0-22,6),overlaps_mm3=overlaps,gaps_mm=gaps))
assert len(rs)==7
print(json.dumps({'status':'actual_current_STEP_nominal_collision_check_not_production_qualification','stack_sha256':sha(a),'power_corridor_sha256':sha(b),'shell_fit_sha256':sha(shellp),'placement_sha256':sha(mp),'parts':rs,'all_nominal_overlap_zero':True,'partial_power_flex_end_transitions_not_qualified':True,'battery_plane_z22_nominal_only':True},indent=2))
