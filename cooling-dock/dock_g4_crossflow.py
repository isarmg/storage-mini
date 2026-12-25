"""Actual G4 opposite-side intake and horizontal QX19 mechanical study, no pressure/electrical engineering approval."""
from pathlib import Path
import argparse,json,hashlib,itertools,math
import cadquery as cq
from dock_g4 import H,profile_solid,shell_parts,wire
from dock_full_face import box,cyl,bounds,overlap,export
PARENT=H/'cad/studies/studio-dock-g4-ring-intake-study.step'
# Only openings on left/right curves; plain closed floor, 8mm feet, 3mm floor/walls.
PSU_SLOTS=[(15+9*j,22+9*j) for j in range(5)]
COLD_SLOTS=[(66+9*j,73+9*j) for j in range(13)]
X0,Y0,Z0=24.,120.5,54.
def model():
 a=cq.Assembly.importStep(str(PARENT));old={n:o.obj.moved(o.loc) for n,o in a.objects.items() if o.obj is not None}
 remove=('CASE_G4','DETACHABLE_','PAN_PERIMETER','CENTRAL_SUPPORT','DEEP_','PSU_DEFLECTOR','PSU_DUAL_PLENUM','PSU_CROSSBOARD','PSU_UNDERPLENUM','AIR_CIRCUIT_FIREWALL','QX19_BODY','LOP60048','FOOT_')
 p={n:g for n,g in old.items() if not n.startswith(remove)}
 _,_,outlets,ports,_=shell_parts()
 slots=[box(-1,y,15,30,Y,93) for y,Y in PSU_SLOTS+COLD_SLOTS]
 case=profile_solid(0,8,97).cut(profile_solid(3,11,98)).cut(*outlets,*ports,*slots,tol=1e-7).clean()
 assert case.isValid() and len(case.Solids())==1;p['CASE_G4']=case
 for i,(x,y) in enumerate(((42,8.5),(42,191.5),(158,8.5),(158,191.5))):p[f'FOOT_{i+1}']=cyl(8,8,x,y,0)
 inner=profile_solid(3,11,98)
 p['LOP60048_UPRIGHT_FULL_ENVELOPE']=box(5,22,16,132,59.5,92.2)
 # Stepped partition upstream sits outside PSU and true QX19 radial clearance, aligns original independent fan lanes downstream.
 sep=box(3,61,11,115,63,97).fuse(box(113,63,11,115,74,97),box(115,72,11,197,74,97)).intersect(inner).clean()
 assert len(sep.Solids())==1;p['AIR_CIRCUIT_FIREWALL_NOT_SAFETY_RATING']=sep
 x,y,z=X0,Y0,Z0
 # Conservative manufacturer-dimension outer occupancy, not native supplier compressor geometry.
 body=cyl(28.35,79.7,x,y,z,(1,0,0))
 tank=cyl(15,67,x+22.7,y+59.5,z,(1,0,0))
 # Ø15 outer tube/terminal clearance proxy; actual OD/profile/terminals not published, do not fabricate from this.
 discharge=cyl(7.5,28.5,x+76,y-28,z,(0,-1,0))
 suction_connection=cyl(8,31.2,x+22.7,y+27,z,(0,1,0))
 terminals=cyl(17,10,x+79.7,y,z,(1,0,0))
 p['QX19_HORIZONTAL_MAIN_SHELL_DIMENSION_ENVELOPE']=body
 p['QX19_SUCTION_TANK_DIMENSION_ENVELOPE']=tank
 p['QX19_DISCHARGE_CLEARANCE_NOT_TUBE']=discharge.cut(body).clean()
 p['QX19_SUCTION_CONNECTION_CLEARANCE_NOT_TUBE']=suction_connection.cut(body,tank).clean()
 p['QX19_TERMINAL_CLEARANCE_PROXY_UNVERIFIED']=terminals
 # Three real-sized conservative rubber grommet cylinders, original QX19-35 Ø14.2+0.5x15; hole pattern PCD74.2.
 mount_centers=[(y-37.1,z),(y+18.55,z+37.1*math.sqrt(3)/2),(y+18.55,z-37.1*math.sqrt(3)/2)]
 for i,(Y,Z) in enumerate(mount_centers,1):p[f'QX19_GROMMET_{i}_OUTER_ENVELOPE']=cyl(7.35,15,x-7,Y,Z,(1,0,0))
 # Nominal upright mounting support concept with actual three rubber cylinder axes, not validated mechanical design.
 bracket=box(15,73,11,17,153,95).cut(box(14,92,30,18,128,77))
 for Y,Z in mount_centers:bracket=bracket.cut(cyl(2.75,2,15,Y,Z,(1,0,0)))
 p['QX19_MOUNT_BRACKET_CONCEPT']=bracket.clean()
 return p,old,slots

def audit(p,old,slots):
 hits={}
 for (n,a),(m,b) in itertools.combinations(p.items(),2):
  v=overlap(a,b)
  if v>.001:hits[n+'/'+m]=round(v,6)
 print('hits',hits,flush=True)
 assert not hits,hits
 assert all(s.isValid() for g in p.values() for s in g.Solids())
 preserve=[n for n in set(p)&set(old) if bounds(p[n])==bounds(old[n]) and abs(p[n].Volume()-old[n].Volume())<1e-6]
 # True *projected* through-side intake apertures from through-wall slot profiles; verify case material removed across each nominal cutter.
 case=p['CASE_G4'];shell0=profile_solid(0,8,97).cut(profile_solid(3,11,98));aa={}
 for lane,rows in [('PSU',PSU_SLOTS),('COND',COLD_SLOTS)]:
  value=0;removed=0
  for y,Y in rows:
   q=box(-1,y,15,30,Y,93);v=overlap(q,case);assert v<.001,(lane,y,v)
   orig=overlap(q,shell0);assert orig>(Y-y)*78*2.9
   removed+=orig;value+=(Y-y)*78
  aa[lane]={'projected_open_mm2':value,'actual_removed_wall_mm3':removed,'slots':len(rows)}
 floor=profile_solid(0,8,11);assert abs(overlap(floor,case)-floor.Volume())<1e-4
 inner=profile_solid(3,11,97)
 out={n:round(g.Volume()-overlap(g,inner),8) for n,g in p.items() if n.startswith(('QX19','LOP60048'))};assert max(out.values())<.001,out
 print('preserved',len(preserve),'intake',aa,flush=True)
 # Cross-sectional geometric void at x=50,90,115,130, before fans, with lane partition at Y61..63 then Y72..74.
 cross={}
 for x in [35,50,90,110,120,130]:
  yy=61 if x<113 else 72
  for k,L,R in [('PSU',3,yy),('COND',yy+2,197)]:
   q=box(x,L,11,x+.01,R,97).intersect(inner)
   a=(q.Volume()-sum(overlap(q,g) for g in p.values()))/.01
   cross[f'{k}_x{x}']=round(a,3)
 return dict(all_pair_intersections_mm3=hits,true_inlet=aa,sealed_floor=True,unchanged_old_parts=len(preserve),unchanged_old_part_names=sorted(preserve),envelope_outside_inner_mm3=out,mechanical_void_sections_mm2=cross,full_QX19_supplier_CAD_verified=False,pressure_circuit=False,psu_airflow_qualified=False,mechanical_fabrication_qualified=False,full_device_dimensions_verified=False)
def run(out):
 out.mkdir(exist_ok=True,parents=True);p,old,slots=model();r=audit(p,old,slots);path=out/'studio-dock-g4-crossflow-study.step';n,b=export(p,path,'Studio G4 opposing side crossflow horizontal compressor reserve');r.update(step_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),solids=n,bounds_mm=b,source_parent_sha256=hashlib.sha256(PARENT.read_bytes()).hexdigest());assert max(abs(a-bb) for a,bb in zip(b,[0,0,0,200,200,100]))<1e-5
 (out/'studio-dock-g4-crossflow-audit.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='unchanged_old_part_names'},indent=2),flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=Path);a=ap.parse_args();run(a.out)
