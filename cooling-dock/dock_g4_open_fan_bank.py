"""Delete the downstream duct and fan-bank separators, only; preserve exact parent B-Reps."""
from pathlib import Path
import argparse,hashlib,itertools,json,lzma,shutil,tempfile
import cadquery as cq
from dock_g4 import H
from dock_full_face import bounds,box,overlap,export
from dock_g4_round_vents import cut_reference,cylindrical_faces
from render_dock_g4_round_vents import mesh,render
PARENT_XZ=H/'cad/studies/studio-dock-g4-round-vents-study.step.xz'
PARENT_SHA='ca90f936bd8f6d8cf33dfe048b4a2d7d2438f47966f75fa239647db3140c1c98'
REMOVE=('DOWNSTREAM_BETWEEN_AIR_LANES_NOT_PSU_COVER','FULL_WIDTH_TOP_SHROUD','LOWER_STEP_SHROUD_1','LOWER_STEP_SHROUD_2','LOWER_STEP_SHROUD_3','SHROUD_LEFT_SEAL','SHROUD_RIGHT_SEAL','SERVICE_ISOLATION_ENDWALL_A','SERVICE_ISOLATION_ENDWALL_B','OUTLET_PSU_SHOULDER_GUIDE','OUTLET_COND_SHOULDER_GUIDE')
def read(path):
 a=cq.Assembly.importStep(str(path));return {n:o.obj.moved(o.loc) for n,o in a.objects.items() if o.obj is not None}
def parent():
 with tempfile.TemporaryDirectory() as tmp:
  path=Path(tmp)/'original.step'
  with lzma.open(PARENT_XZ,'rb') as src,path.open('wb') as dst:shutil.copyfileobj(src,dst)
  assert hashlib.sha256(path.read_bytes()).hexdigest()==PARENT_SHA
  return read(path)
def model(old):
 assert all(n in old for n in REMOVE)
 p={n:g for n,g in old.items() if n not in REMOVE};assert 'PSU_INLET_GUIDE_ENDS_AT_FAN_X133' in p and abs(bounds(p['PSU_INLET_GUIDE_ENDS_AT_FAN_X133'])[3]-133)<1e-5
 return p

def preview(p,out):
 # True geometry base panel cutaway, not floating components. Do not render opaque perforated shell just to hide it.
 q=dict(p);q['CASE_G4']=p['CASE_G4'].intersect(box(-1,-1,-1,201,201,11));m=mesh(q)
 omit=('LIFT_OFF','TOP_SSD_CONTACT');render(m,140,36,omit,3.8,(100,100,48)).save(out/'dock-g4-open-fan-bank-internal.png')
 render(m,-90,90,omit,4.1,(100,100,50)).save(out/'dock-g4-open-fan-bank-top.png')
 render(m,0,25,omit,3.85,(100,100,47)).save(out/'dock-g4-open-fan-bank-outlet-side.png')
 fan_view(p,out)
 print('real previews',flush=True)

def fan_view(p,out):
 # Only for viewing geometry, shell/fin bank and actual straight tube witnesses hidden. Actual CAD retains them unchanged.
 q={n:g for n,g in p.items() if not (n=='CASE_G4' or any(k in n for k in ('LIFT_OFF','TOP_SSD_CONTACT','COPPER_FIN','TUBE_VISUAL')))}
 render(mesh(q),0,0,(),5.15,(100,100,50),w=1220,h=650).save(out/'dock-g4-open-fan-bank-visible-frames.png')
 frames_only(p,out)

def frames_only(p,out):
 q={n:g for n,g in p.items() if n.startswith('FAN_9GA_FRAME_')};assert len(q)==3
 render(mesh(q),0,0,(),5.15,(152,100,64),w=1220,h=500).save(out/'dock-g4-open-fan-bank-frames-only.png')

def verify(p,old):
 assert set(old)-set(p)==set(REMOVE) and set(p)-set(old)==set()
 n=sum(len(g.Solids()) for g in p.values());removed_solids=sum(len(old[k].Solids()) for k in REMOVE);assert n==sum(len(g.Solids()) for g in old.values())-removed_solids;print('retained solids',n,'removed actual solids',removed_solids,flush=True)
 assert all(g.isValid() for g in p.values());d=bounds(cq.Compound.makeCompound(list(p.values())));assert max(abs(a-b) for a,b in zip(d,[0,0,0,200,200,100]))<1e-5
 unchanged={}
 for k in p:
  a,b=p[k],old[k]
  delta=max(abs(x-y) for x,y in zip(bounds(a),bounds(b)));vol=abs(a.Volume()-b.Volume());assert delta<1e-5 and vol<.01,(k,delta,vol);unchanged[k]={'max_bbox_delta_mm':delta,'volume_delta_mm3':vol}
 print('unchanged complete component list',len(unchanged),flush=True)
 # Parent shell full original solid is a superset; if no overlap with parent unperforated reference, no overlap with new unchanged perforated shape.
 base=cut_reference();hits={}
 for (n1,g),(n2,h) in itertools.combinations(p.items(),2):
  a=base if n1=='CASE_G4' else g;b=base if n2=='CASE_G4' else h;v=overlap(a,b)
  if v>.001 and 'CASE_G4' in (n1,n2):v=overlap(g,h)
  if v>.001:hits[n1+'/'+n2]=round(v,8)
 assert not hits,hits
 a,b=cylindrical_faces(old['CASE_G4']),cylindrical_faces(p['CASE_G4']);assert len(a)==len(b)==2586 and set(a)==set(b);area=max(abs(a[k]-b[k]) for k in a);assert area<.001
 # Check actual full-sized fan frames remain, and no intermediate/downstream guide remains.
 fan={k:[round(bounds(p[k])[i+3]-bounds(p[k])[i],6) for i in range(3)] for k in [f'FAN_9GA_FRAME_{i}' for i in range(1,4)]};assert all(g==[38,60,60] for g in fan.values())
 return dict(parent_sha256=PARENT_SHA,solids=n,removed_native_solids=removed_solids,bounds_mm=d,removed_components=list(REMOVE),unchanged_retained_components=unchanged,all_pair_intersections_mm3=hits,retained_hole_axes=len(b),max_hole_surface_area_delta_mm2=area,fan_frame_dimensions_mm=fan,upstream_PSU_guide_ends_at_X=133,downstream_shared_air_path=True,independent_branch_airflow_model_applicable=False,airflow_qualified=False,fabrication_qualified=False,service_port_coordinates_unchanged=True,structure_and_recirc_risk_not_qualified=True)

def run(out):
 out.mkdir(exist_ok=True,parents=True);old=parent();p=model(old);preview(p,out)
 step=out/'studio-dock-g4-open-fan-bank-study.step';n,b=export(p,step,'Studio G4 open shared fan-bank outlet, no downstream duct');assert n==sum(len(g.Solids()) for g in p.values())
 print('exported',n,b,flush=True)
 # The same full actual geometry is independently imported and compared to actual parent objects.
 q=read(step);r=verify(q,old);r.update(step_sha256=hashlib.sha256(step.read_bytes()).hexdigest())
 (out/'studio-dock-g4-open-fan-bank-audit.json').write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k!='unchanged_retained_components'},flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=Path);a=ap.parse_args();run(a.out)
