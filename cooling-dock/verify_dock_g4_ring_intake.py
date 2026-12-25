"""Independent actual STEP import: full collision scan and bore/partition verification."""
import argparse,hashlib,itertools,json,math
from pathlib import Path
import cadquery as cq
from dock_full_face import bounds,overlap,box,cyl
from dock_g4_ring_intake import plate_bores, TABS, PARENT

def load(path):
 a=cq.Assembly.importStep(str(path));return {n:o.obj.moved(o.loc) for n,o in a.objects.items() if o.obj is not None}
def run(path,audit):
 p=load(path);old=load(PARENT);ss=[s for g in p.values() for s in g.Solids()];assert len(ss)==115 and all(s.isValid() for s in ss)
 b=bounds(cq.Compound.makeCompound(ss));assert max(abs(x-y) for x,y in zip(b,[0,0,0,200,200,100]))<1e-5
 collisions={}
 for (n,g),(m,h) in itertools.combinations(p.items(),2):
  v=overlap(g,h)
  if v>.001:collisions[n+'/'+m]=v
 assert not collisions,collisions
 keep=(set(old)&set(p))-{'CASE_G4','PSU_DUAL_PLENUM_FLOOR_SEPARATOR'}
 assert len(keep)==108
 assert all(max(abs(x-y) for x,y in zip(bounds(old[n]),bounds(p[n])))<1e-5 and abs(old[n].Volume()-p[n].Volume())<1e-4 for n in keep)
 plate=p['DETACHABLE_3MM_PERFORATED_G4_COVER'];groups=audit['holes_xy'];count=plate_bores(plate,groups);assert count==416
 # Verify the actual panel's full thickness and each bore through z17.9 to 18.1 with the actual partitions.
 for lane,rows in groups.items():
  for x,y in rows:
   if lane=='PSU':assert x+2.5<131 and y+2.5<110
   else:assert (x-2.5>133 and y-2.5>74) or y-2.5>112
 # Exact new underplenum-to-upper route. Check separator is continuous across front half except outer wall.
 probes={
  'PSU_low_cross_y75': box(3,75,18,131,75.01,29),
  'PSU_turnup_z30':box(3,98.1,29.99,131,109.9,30),
  'left_partition':box(131,20,18,133,70,31.5),
 }
 areas={}
 for n,g in probes.items():
  v=sum(overlap(g,h) for h in p.values());areas[n]=round((g.Volume()-v)/.01,5) if 'partition' not in n else round(v/g.Volume(),6)
 assert areas['PSU_low_cross_y75']==1408 and abs(areas['PSU_turnup_z30']-1510.4)<.001
 assert areas['left_partition']>.999
 return dict(step_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),readback_solids=len(ss),readback_bounds_mm=b,all_part_pairs_collisions_mm3=collisions,preserved_component_count=len(keep),actual_bore_count_including_mounts=count,real_psu_section_checks=areas,airflow_qualified=False,fabrication_qualified=False)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('step',type=Path);ap.add_argument('audit',type=Path);ap.add_argument('output',type=Path);a=ap.parse_args();r=run(a.step,json.loads(a.audit.read_text()));a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
