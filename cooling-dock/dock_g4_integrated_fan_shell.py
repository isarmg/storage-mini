"""Single contiguous three-aperture fan housing concept, no intermediate slot. No commercial module modification or rotor model."""
from pathlib import Path
import argparse,hashlib,json,itertools,lzma,shutil,tempfile,math
import cadquery as cq,numpy as np
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from dock_g4 import H,profile_solid
from dock_full_face import box,cyl,overlap,export
from dock_g4_round_vents import cut_reference,cylindrical_faces
from dock_g4_open_fan_bank import read
from render_dock_g4_round_vents import mesh,render
PARENT_XZ=H/'cad/studies/studio-dock-g4-open-fan-bank-study.step.xz'
PARENT_SHA='4ca2e33c80e5b5ebe7dcd18dcf12e78172764ac0141aedd12ae32d8ca7607178'
FANS=['FAN_9GA_FRAME_'+str(i) for i in range(1,4)]
NAME='ONE_PIECE_THREE_FAN_HOUSING_CONCEPT_NO_ROTORS'
CENTERS=(44.,104.,164.)
def precise_bounds(g):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(g.wrapped,b,False,False);return list(b.Get())
def parent():
 with tempfile.TemporaryDirectory() as tmp:
  path=Path(tmp)/'open-parent.step'
  with lzma.open(PARENT_XZ,'rb') as src,path.open('wb') as dst:shutil.copyfileobj(src,dst)
  assert hashlib.sha256(path.read_bytes()).hexdigest()==PARENT_SHA
  return read(path)
def fan_shell():
 g=box(133,14,34,171,194,94).cut(*[cyl(27.5,38,133,y,64,(1,0,0)) for y in CENTERS]).clean()
 assert len(g.Solids())==1 and g.isValid();assert abs(g.Volume()-(180*60-3*math.pi*27.5**2)*38)<1e-4
 return g

def model(old):
 assert all(k in old for k in FANS) and NAME not in old;p={n:g for n,g in old.items() if n not in FANS};p[NAME]=fan_shell();return p

def display(p):
 return [(n,v,t,np.array([.22,.25,.28]) if n==NAME else c) for n,v,t,c in mesh(p)]
def housing_views(out):
 m=display({NAME:fan_shell()})
 render(m,-35,24,(),4.65,(152,104,64),w=1220,h=650).save(out/'dock-g4-integrated-fan-shell-assembly.png')
 render(m,0,0,(),5.15,(152,104,64),w=1220,h=550).save(out/'dock-g4-integrated-fan-shell-front.png')
 render(m,0,90,(),5.0,(152,104,64),w=1220,h=550).save(out/'dock-g4-integrated-fan-shell-top.png')
def preview(p,out):
 housing_views(out);q=dict(p);q['CASE_G4']=p['CASE_G4'].intersect(box(-1,-1,-1,201,201,11));render(display(q),140,36,('LIFT_OFF','TOP_SSD_CONTACT'),3.8,(100,100,48)).save(out/'dock-g4-integrated-fan-shell-internal.png');print('actual preview',flush=True)

def verify(p,old):
 assert set(p)-set(old)=={NAME} and set(old)-set(p)==set(FANS);n=sum(len(g.Solids()) for g in p.values());assert n==sum(len(g.Solids()) for g in old.values())-2==97
 assert all(g.isValid() for g in p.values());g=p[NAME];assert len(g.Solids())==1 and g.Volume()>0;bb=precise_bounds(g);assert max(abs(a-b) for a,b in zip(bb,[133,14,34,171,194,94]))<1e-5
 inner=profile_solid(3,11,97);assert abs(g.Volume()-overlap(g,inner))<.001
 keep={}
 for k in set(old)&set(p):
  a,b=old[k],p[k];delta=max(abs(x-y) for x,y in zip(precise_bounds(a),precise_bounds(b)));vol=abs(a.Volume()-b.Volume());assert delta<1e-5 and vol<.01,(k,delta,vol);keep[k]={'max_bbox_delta_mm':delta,'volume_delta_mm3':vol}
 base=cut_reference();hits={}
 for (n1,a),(n2,b) in itertools.combinations(p.items(),2):
  A=base if n1=='CASE_G4' else a;B=base if n2=='CASE_G4' else b;v=overlap(A,B)
  if v>.001 and 'CASE_G4' in (n1,n2):v=overlap(a,b)
  if v>.001:hits[n1+'/'+n2]=round(v,8)
 assert not hits,hits
 cells={};guide=p['PSU_INLET_GUIDE_ENDS_AT_FAN_X133'];assert abs(precise_bounds(guide)[3]-133)<1e-5
 for i,(y,old_name) in enumerate(zip(CENTERS,FANS),1):
  aperture=cyl(27.5,38,133,y,64,(1,0,0));assert overlap(aperture,g)<.001
  old_bb=precise_bounds(old[old_name]);old_center=(old_bb[1]+old_bb[4])/2;cells[str(i)]={'old_center_y_mm':old_center,'new_center_y_mm':y,'new_center_distance_mm':60,'shift_y_mm':y-old_center,'diameter_mm':55,'clear_through_volume_mm3':aperture.Volume()}
 assert overlap(g,box(133,68,34,171,74,94))>0 # former 6mm slot now contains housing except new bore edge.
 # Entire outer envelope between former modules now one solid, and only three full circular bores.
 assert abs(g.Volume()-(180*60-3*math.pi*27.5**2)*38)<.001
 sh0,sh1=cylindrical_faces(old['CASE_G4']),cylindrical_faces(p['CASE_G4']);assert len(sh0)==len(sh1)==2586 and set(sh0)==set(sh1);area=max(abs(sh0[k]-sh1[k]) for k in sh0);assert area<.001
 d=precise_bounds(cq.Compound.makeCompound(list(p.values())));assert max(abs(a-b) for a,b in zip(d,[0,0,0,200,200,100]))<1e-5
 old_fin_y=[15,70];old_ap_y=[10.5,65.5];new_ap_y=[16.5,71.5]
 return dict(parent_step_sha256=PARENT_SHA,solids=n,removed_named_parts=FANS,added_named_parts=[NAME],unchanged_retained_parts=keep,all_pair_intersections_mm3=hits,one_piece_housing_native_solid=True,fan_housing_bbox_mm=bb,fan_housing_dimensions_mm=[38,180,60],three_nominal_apertures=cells,original_6mm_open_slot_removed=True,PSU_first_aperture_Y_extent_mm=new_ap_y,PSU_fin_Y_extent_mm=old_fin_y,old_PSU_fin_y_coverage_mm=min(old_fin_y[1],old_ap_y[1])-max(old_fin_y[0],old_ap_y[0]),new_PSU_fin_y_coverage_mm=min(old_fin_y[1],new_ap_y[1])-max(old_fin_y[0],new_ap_y[0]),PSU_guide_y_nominal_gap_to_first_aperture_mm=72-new_ap_y[1],PSU_guide_retained_to_X133=True,retained_round_vent_axes=len(sh1),max_hole_surface_area_delta_mm2=area,shared_downstream_path=True,commercial_9GA_manufacturer_housing_qualified=False,independent_rotors_not_modeled=True,attachment_fasteners_strength_vibration_qualified=False,airflow_qualified=False,fabrication_qualified=False,bounds_mm=d)

def run(out):
 out.mkdir(exist_ok=True,parents=True);old=parent();p=model(old);preview(p,out);step=out/'studio-dock-g4-integrated-fan-shell-study.step';n,b=export(p,step,'G4 one-piece 180mm three-aperture fan housing concept no slot');assert n==97;print('real STEP export',n,b,flush=True)
 # Re-read exact parent so display tessellation does not affect CAD comparison; exact analytic bbox ignores triangulation.
 r=verify(read(step),parent());r['step_sha256']=hashlib.sha256(step.read_bytes()).hexdigest();(out/'studio-dock-g4-integrated-fan-shell-audit.json').write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k!='unchanged_retained_parts'},flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--preview-only',action='store_true');a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True);housing_views(a.out) if a.preview_only else run(a.out)
