"""Independent STEP import and geometric evidence; not pressure, thermal or manufacturing qualification."""
from pathlib import Path
import argparse,hashlib,json,itertools
import cadquery as cq
from dock_full_face import box,bounds,overlap
from dock_g4 import profile_solid
from dock_g4_crossflow import PARENT,PSU_SLOTS,COLD_SLOTS

def read(path):
 a=cq.Assembly.importStep(str(path));return {n:o.obj.moved(o.loc) for n,o in a.objects.items() if o.obj is not None}
def run(path,baseline):
 p=read(path);ss=[s for g in p.values() for s in g.Solids()];assert len(ss)==110 and all(s.isValid() for s in ss)
 b=bounds(cq.Compound.makeCompound(ss));assert max(abs(x-y) for x,y in zip(b,[0,0,0,200,200,100]))<1e-5
 hits={}
 for (n,g),(m,h) in itertools.combinations(p.items(),2):
  v=overlap(g,h)
  if v>.001:hits[n+'/'+m]=v
 assert not hits,hits
 c=p['CASE_G4'];floor=profile_solid(0,8,11);assert abs(overlap(c,floor)-floor.Volume())<1e-4
 open_areas={}
 for lane,slots in [('PSU',PSU_SLOTS),('COND',COLD_SLOTS)]:
  a=0
  for y,Y in slots:
   q=box(-1,y,15,30,Y,93);assert overlap(q,c)<.001;a+=(Y-y)*78
  open_areas[lane]=a
 # Actual read-back shape bounds, compare real full envelopes without cropping.
 dims={n:[round(bounds(p[n])[i+3]-bounds(p[n])[i],5) for i in range(3)] for n in ('LOP60048_UPRIGHT_FULL_ENVELOPE','QX19_HORIZONTAL_MAIN_SHELL_DIMENSION_ENVELOPE','QX19_SUCTION_TANK_DIMENSION_ENVELOPE',*['FAN_9GA_FRAME_'+str(i) for i in range(1,4)],*['QX19_GROMMET_'+str(i)+'_OUTER_ENVELOPE' for i in range(1,4)])}
 assert dims['LOP60048_UPRIGHT_FULL_ENVELOPE']==[127,37.5,76.2]
 assert dims['QX19_HORIZONTAL_MAIN_SHELL_DIMENSION_ENVELOPE']==[79.7,56.7,56.7]
 assert dims['QX19_SUCTION_TANK_DIMENSION_ENVELOPE']==[67,30,30]
 assert all(dims['FAN_9GA_FRAME_'+str(i)]==[38,60,60] for i in range(1,4))
 assert all(dims['QX19_GROMMET_'+str(i)+'_OUTER_ENVELOPE']==[15,14.7,14.7] for i in range(1,4))
 s=p['AIR_CIRCUIT_FIREWALL_NOT_SAFETY_RATING'];assert len(s.Solids())==1 and abs(bounds(s)[2]-11)<1e-5 and abs(bounds(s)[5]-97)<1e-5
 old=read(PARENT);keep=baseline['unchanged_old_part_names'];assert len(keep)==93
 assert all(max(abs(x-y) for x,y in zip(bounds(old[n]),bounds(p[n])))<1e-5 and abs(old[n].Volume()-p[n].Volume())<.0001 for n in keep)
 # Mean Well ±1mm tolerance, 3mm underside maximum, nominal 37.5 envelope preserved in STEP.
 # Tolerance can touch fan x133; centered expansion actually intersects curved shell.
 def tolerance(q):
  return {n:round(overlap(q,g),8) for n,g in p.items() if n!='LOP60048_UPRIGHT_FULL_ENVELOPE' and overlap(q,g)>.001}
 max_shift=box(5,22,15.5,133,60.5,92.7);max_center=box(4.5,22,15.5,132.5,60.5,92.7)
 tol=dict(nominal_box_mm=[127,37.5,76.2],max_box_mm=[128,38.5,77.2],center_expansion_collisions_mm3=tolerance(max_center),x_anchored_collisions_mm3=tolerance(max_shift),nominal_positive_assembly_clearance_qualified=False,max_x_is_fan_face_mm=133.)
 assert not tol['x_anchored_collisions_mm3'] and 'CASE_G4' in tol['center_expansion_collisions_mm3']
 return dict(psu_tolerance_witness=tol,step_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),readback_solids=len(ss),readback_bounds_mm=b,step_readback_pairwise_collision_mm3=hits,actual_closed_floor_mm3=floor.Volume(),readback_intake_projected_area_mm2=open_areas,readback_envelope_dimensions_mm=dims,actual_partition_solid_count=1,actual_partition_z=[11,97],unchanged_93_envelopes=True,psu_and_complete_compressor_qualified=False)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('step',type=Path);ap.add_argument('baseline',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();r=run(a.step,json.loads(a.baseline.read_text()));a.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
