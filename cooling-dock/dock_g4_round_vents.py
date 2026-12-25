"""G4 true local-normal honeycomb round perforations, exact 45-degree edge limits."""
from pathlib import Path
import argparse,math,json,itertools,hashlib
import cadquery as cq,numpy as np
from scipy.interpolate import BSpline
from dock_g4 import H,SCALE,segments,profile_solid,shell_parts
from dock_full_face import bounds,box,cyl,overlap,export
PARENT=H/'cad/studies/studio-dock-g4-crossflow-study.step'
D=2.;P=3.15;V=P*math.sqrt(3)/2

def curve_side(side,wall=0):
 ids=[7,8,9] if side=='LEFT' else [3,2,1]
 arr=[];directions=[];params=[]
 for i in ids:
  s=segments(wall)[i];b=BSpline(s['knots'],np.asarray(s['poles_mm'])*SCALE+100,s['degree']);t=np.linspace(0,1,12001) if side=='LEFT' else np.linspace(1,0,12001)
  a=b(t);v=b(t,nu=1)*(1 if side=='LEFT' else -1);v/=np.linalg.norm(v,axis=1)[:,None]
  arr.append(a[:-1] if i!=ids[-1] else a);directions.append(v[:-1] if i!=ids[-1] else v)
 xy=np.concatenate(arr);tan=np.concatenate(directions);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
 norm=np.c_[-tan[:,1],tan[:,0]] if side=='LEFT' else np.c_[tan[:,1],-tan[:,0]]
 return xy,tan,norm,arc

def candidate_rows(side):
 xy,tan,norm,outer_arc=curve_side(side);inn,_,_,arc=curve_side(side,3);rows=[]
 for j,z in enumerate(np.arange(14.5 if side=='LEFT' else 37.5,93.5,V)):
  for s in np.arange(1.65+(j%2)*P/2,arc[-1]-1.65,P):
   q=np.array([np.interp(s,arc,xy[:,i]) for i in (0,1)]);n=np.array([np.interp(s,arc,norm[:,i]) for i in (0,1)]);n/=np.linalg.norm(n);t=np.array([-n[1],n[0]])
   # Explicit projected Y range including local inner normal sweep and radius to avoid partition/connector lanes.
   a=q-3*n;lo=min(q[1],a[1])-D/2*abs(t[1]);hi=max(q[1],a[1])+D/2*abs(t[1]);y=q[1]
   if side=='LEFT':
    if any(hi>lo0-1.0 and lo<hi0+1.0 and z+D/2>z0-1.0 and z-D/2<z1+1.0 for lo0,hi0,z0,z1 in [(152,180,13.5,31.5),(120,130,16,20.6),(138.5,144.5,14.5,20.5),(145.2,151.2,14.5,20.5)]):continue
    if hi<60.3:lane='PSU'
    elif lo>63.7:lane='COND'
    else:continue
   else:
    if hi<71.3 and z-D/2> (42 if y<48 else 36):lane='PSU'
    elif lo>74.7 and z-D/2>34:lane='COND'
    else:continue
    # Keep original right service region below exhaust; no hole shares AC, USB or switches.
    # right service openings now completely closed; fin path height remains
   rows.append(dict(side=side,lane=lane,row=j,s_mm=float(s),center=[float(q[0]),float(q[1]),float(z)],normal=[float(n[0]),float(n[1]),0.],inner_arc_limits=[float(s-1.65),float(arc[-1]-s-1.65)]))
 return rows

def bore(d,r=D/2,inside=4.2,outside=1.0):
 x,y,z=d['center'];nx,ny,nz=d['normal'];return cyl(r,inside+outside,x+outside*nx,y+outside*ny,z,(-nx,-ny,0))

def inner_probe(d):
 x,y,z=d['center'];nx,ny,_=d['normal'];return cyl(D/2-.02,.65,x-3.05*nx,y-3.05*ny,z,(-nx,-ny,0))

def build(out=None):
 a=cq.Assembly.importStep(str(PARENT));old={n:o.obj.moved(o.loc) for n,o in a.objects.items() if o.obj is not None};p=dict(old)
 ports,service=left_service();base=cut_reference()
 p.update(service)
 p['QX19_MOUNT_BRACKET_CONCEPT']=p['QX19_MOUNT_BRACKET_CONCEPT'].intersect(box(-1,-1,-1,201,151,101)).cut(box(14,119,12.5,18,131,24.3)).clean()
 assert len(p['QX19_MOUNT_BRACKET_CONCEPT'].Solids())==1
 # Upstream blanks close fin-side bypass before fin bank. Old downstream blanks would cover required 45-degree shoulder holes.
 p['OUTLET_PSU_SHOULDER_GUIDE']=box(171,10,42,172.5,15,95)
 p['OUTLET_COND_SHOULDER_GUIDE']=box(171,185,34,172.5,192,95)
 sep=p.pop('AIR_CIRCUIT_FIREWALL_NOT_SAFETY_RATING')
 p['PSU_INLET_GUIDE_ENDS_AT_FAN_X133']=sep.intersect(box(-1,-1,-1,133,201,101)).clean()
 p['DOWNSTREAM_BETWEEN_AIR_LANES_NOT_PSU_COVER']=sep.intersect(box(133,-1,-1,201,201,101)).clean()
 obstacles={n:g for n,g in p.items() if n!='CASE_G4'};obs_bounds={n:bounds(g) for n,g in obstacles.items()};rows=[];blocked=[]
 for side in ('LEFT','RIGHT'):
  for d in candidate_rows(side):
   q=inner_probe(d);qb=bounds(q);h={n:round(v,6) for n,g in obstacles.items() if all(qb[i+3]>obs_bounds[n][i] and obs_bounds[n][i+3]>qb[i] for i in range(3)) and (v:=overlap(q,g))>.0005}
   if h:blocked.append({**d,'obstructions_mm3':h});continue
   rows.append(d)
 print('candidates',len(rows),'blocked',len(blocked),'obstacles',sorted(set(k for d in blocked for k in d['obstructions_mm3'])),flush=True)
 if out:
  out.mkdir(exist_ok=True,parents=True);(out/'round-vent-layout-initial.json').write_text(json.dumps({'accepted':rows,'blocked':blocked},indent=2)+'\n')
 # Partition full wall into central straight panel and four curved ends, only for fast exact construction.
 # Do not omit holes crossing construction seams: the actual cylinder is cut in every overlapping region.
 ylo=49.1828; yhi=150.8172
 # exact transitions from original source straight endpoints; no guessed rounding.
 xy,_,_,_=curve_side('LEFT');ylo=float(xy[12000,1]);yhi=float(xy[24000,1]);print('seams',ylo,yhi,flush=True)
 pieces=[]
 zones=[]
 # Bands across X left, middle, right; center bulk and bottom remain unperforated.
 for name,x0,x1,y0,y1 in [('LF',-1,30,ylo,yhi),('LB',-1,30,-1,ylo),('LT',-1,30,yhi,201),('RF',170,201,ylo,yhi),('RB',170,201,-1,ylo),('RT',170,201,yhi,201)]:
  zones.append((name,x0,x1,y0,y1))
 middle=base.intersect(box(30,-1,-1,170,201,101)).clean();pieces.append(middle)
 for name,x0,x1,y0,y1 in zones:
  side='LEFT' if name.startswith('L') else 'RIGHT';cutters=[bore(d) for d in rows if d['side']==side and y0-D/2-4<d['center'][1]<y1+D/2+4]
  # split vertical slab into 4 bands, keeping every cutter crossing neighboring bands
  for k,(z0,z1) in enumerate([(7.9,33),(33,55),(55,77),(77,97.1)]):
   slab=base.intersect(box(x0,y0,z0,x1,y1,z1)).clean()
   if not slab.Solids():continue
   cs=[q for q in cutters if bounds(q)[2]<z1 and bounds(q)[5]>z0]
   if cs:slab=slab.cut(*cs,tol=1e-7).clean()
   assert slab.isValid(),(name,k);pieces.append(slab);print('zone',name,k,len(cs),flush=True)
 # Fuse construction-only boundaries. Exact same physical BRep geometry remains one shell, cut holes unchanged.
 cut=pieces[0].fuse(*pieces[1:],tol=1e-7).clean();print('fused shell',len(cut.Solids()),cut.isValid(),flush=True)
 assert len(cut.Solids())==1 and cut.isValid()
 p['CASE_G4']=cut
 return p,old,base,rows,blocked

def axis_key(x,y,z,nx,ny):
 if nx<0:nx,ny=-nx,-ny
 return tuple(round(a,5) for a in (nx,ny,-ny*x+nx*y,z))

def cylindrical_faces(g):
 from OCP.BRepAdaptor import BRepAdaptor_Surface
 out={}
 for f in g.Faces():
  if f.geomType()!='CYLINDER':continue
  a=BRepAdaptor_Surface(f.wrapped,True);c=a.Cylinder()
  if abs(c.Radius()-D/2)>1e-5:continue
  loc=c.Axis().Location();v=c.Axis().Direction();k=axis_key(loc.X(),loc.Y(),loc.Z(),v.X(),v.Y());out[k]=out.get(k,0)+f.Area()
 return out

def left_service():
 # Preserve original full service volume dimensions, move to left bottom. USB moved away from 45° shoulder for flush straight-wall plug approach.
 p={'AC_C14_SERVICE_VOLUME':box(8,152,13.5,27,180,31.5),'PD_SERVICE_VOLUME':box(3,120,13.5,16,130,23.3),'SWITCH_ENVELOPE_1':cyl(2.95,8,3,141.5,17.5,(1,0,0)),'SWITCH_ENVELOPE_2':cyl(2.95,8,3,148.2,17.5,(1,0,0))}
 c=[box(-1,152,13.5,8,180,31.5),box(-1,120,16,3,130,20.6),cyl(3,6,-3,141.5,17.5,(1,0,0)),cyl(3,6,-3,148.2,17.5,(1,0,0))]
 return c,p

def cut_reference():
 ports,_=left_service();return profile_solid(0,8,97).cut(profile_solid(3,11,98)).cut(*ports).clean()

def audit(p,old,base,rows,blocked):
 hits={}
 for (n,g),(m,h) in itertools.combinations(p.items(),2):
  # Unperforated referenced shell is geometric superset: prove no collision with it first, only if needed test complex perforated BRep.
  a=base if n=='CASE_G4' else g;b=base if m=='CASE_G4' else h;v=overlap(a,b)
  if v>.001 and ('CASE_G4' in (n,m)):v=overlap(g,h)
  if v>.001:hits[n+'/'+m]=round(v,6)
 assert not hits,hits;print('collisions',hits,flush=True)
 assert all(s.isValid() for g in p.values() for s in g.Solids())
 case=p['CASE_G4'];actual_faces=cylindrical_faces(case)
 counts={k:0 for k in ('LEFT_PSU','LEFT_COND','RIGHT_PSU','RIGHT_COND')};vol=0;parts=[];used=set();maxdiff=0
 obstacles={n:g for n,g in p.items() if n!='CASE_G4'};obs_bounds={n:bounds(g) for n,g in obstacles.items()}
 for j,d in enumerate(rows):
  q=bore(d);x,y,z=d['center'];nx,ny,_=d['normal']
  # The exact straight segment is planar and 3 mm thick; only use closed cylinder when its entire diameter is strictly inside straight y range.
  if abs(ny)<1e-10 and 50.183<y<149.817:
   g=cyl(D/2,3,x,y,z,(-nx,0,0))
  else:g=q.intersect(base)
  removed=g.Volume();assert removed>math.pi*(D/2)**2*2.8,(j,removed)
  # Exact cylinder wall area of the independent unperforated solid clip must equal the real shell hole face area.
  fs=cylindrical_faces(g);assert len(fs)==1,(j,fs);k,val=next(iter(fs.items()))
  if k not in actual_faces:
   k=min(actual_faces,key=lambda u:max(abs(a-b) for a,b in zip(k,u)));assert max(abs(a-b) for a,b in zip(next(iter(fs)),k))<5e-5,(j,k,fs)
  diff=abs(actual_faces[k]-val);maxdiff=max(maxdiff,diff);assert diff<.001,(j,diff,val,actual_faces[k]);assert k not in used;used.add(k)
  inner=inner_probe(d);qb=bounds(inner);assert all(overlap(inner,h)<.0005 for n,h in obstacles.items() if all(qb[i+3]>obs_bounds[n][i] and obs_bounds[n][i+3]>qb[i] for i in range(3)))
  counts[d['side']+'_'+d['lane']]+=1;vol+=removed;parts.append(g)
  if j%250==0:print('verified cylinder wall area',j,flush=True)
 check=base.Volume()-case.Volume();assert len(used)==len(rows)==len(actual_faces)
 print('standard volume residual mm3',check-vol,'relative',abs(check-vol)/vol,flush=True)
 # Conservative bound on geometric integration residual, independently backed by exact all-hole area/edge clearance checks below.
 assert abs(check-vol)/vol<5e-5,(check,vol)
 # Explicit OCP integration tolerances for the original curved full shell volume. Check difference convergence, not spurious byte equality.
 precise={}
 for tol in (1e-6,1e-8):
  x=base.Volume(tol)-case.Volume(tol);precise[str(tol)]={'whole_shell_delta_mm3':x,'vs_independent_bore_sum_default_mm3':x-vol};print('integration',tol,x,flush=True)
 assert abs(precise['1e-06']['whole_shell_delta_mm3']-precise['1e-08']['whole_shell_delta_mm3'])/vol<5e-5
 assert abs(precise['1e-08']['whole_shell_delta_mm3']-vol)/vol<5e-5

 minweb=1e9;minpair=None;tested=0
 for i,d in enumerate(rows):
  for j,e in enumerate(rows[i+1:],i+1):
   if d['side']!=e['side'] or abs(d['s_mm']-e['s_mm'])>P*1.2 or abs(d['center'][2]-e['center'][2])>V*1.2:continue
   dist=parts[i].distance(parts[j]);tested+=1
   if dist<minweb:minweb=dist;minpair=(i,j)
 assert minweb>=1.0,(minweb,minpair)
 # Exact nearest distance to the vertical 45-degree dividing planes. Only end rows need finite plane tests; mesh signed margin is additional.
 edge_margin=1e9;exact_margin=1e9;plane_tests=0
 def plane(a,b):
  return cq.Face.makeFromWires(cq.Wire.makePolygon([cq.Vector(*q) for q in [(a[0],a[1],-10),(b[0],b[1],-10),(b[0],b[1],110),(a[0],a[1],110),(a[0],a[1],-10)]]))
 planes={'LEFT':[plane((-50,-50),(250,250)),plane((-50,250),(250,-50))],'RIGHT':[plane((-50,250),(250,-50)),plane((-50,-50),(250,250))]}
 for d,g in zip(rows,parts):
  if min(d['inner_arc_limits'])>10:continue
  v,_=g.tessellate(.01,.03);pts=np.array([(q.x,q.y,q.z) for q in v]);a=pts[:,1]-pts[:,0] if d['side']=='LEFT' else pts[:,1]+pts[:,0]-200;b=200-pts[:,0]-pts[:,1] if d['side']=='LEFT' else pts[:,0]-pts[:,1]
  edge_margin=min(edge_margin,float(a.min()/math.sqrt(2)),float(b.min()/math.sqrt(2)))
  for face in planes[d['side']]:exact_margin=min(exact_margin,g.distance(face));plane_tests+=1
 assert edge_margin>0.2 and exact_margin>0.2,(edge_margin,exact_margin)
 floor=profile_solid(0,8,11);assert abs(overlap(floor,base)-floor.Volume())<1e-4;assert min(d['center'][2]-D/2 for d in rows)>11
 ports,service=left_service();service_check={}
 for n,q in zip(service,ports):
  a={k:round(overlap(q,base if k=='CASE_G4' else h),8) for k,h in p.items() if k!=n and overlap(q,base if k=='CASE_G4' else h)>.0005};assert not a,(n,a)
  assert abs(old[n].Volume()-p[n].Volume())<1e-5
  service_check[n]={'approach_obstructions_mm3':a,'old_full_volume_mm3':old[n].Volume(),'new_full_volume_mm3':p[n].Volume()}
 bracket=p['QX19_MOUNT_BRACKET_CONCEPT'];contact={}
 for i in (1,2,3):
  g=p[f'QX19_GROMMET_{i}_OUTER_ENVELOPE'].translate((-.01,0,0));old_c=overlap(g,old['QX19_MOUNT_BRACKET_CONCEPT'])/.01;new_c=overlap(g,bracket)/.01;assert abs(old_c-new_c)<.001;contact[str(i)]=new_c
 keep=[n for n in set(p)&set(old) if n not in ('CASE_G4','OUTLET_PSU_SHOULDER_GUIDE','OUTLET_COND_SHOULDER_GUIDE','QX19_MOUNT_BRACKET_CONCEPT',*service)]
 assert all(max(abs(x-y) for x,y in zip(bounds(p[n]),bounds(old[n])))<1e-5 and abs(p[n].Volume()-old[n].Volume())<1e-4 for n in keep)
 u=p['PSU_INLET_GUIDE_ENDS_AT_FAN_X133'];v=p['DOWNSTREAM_BETWEEN_AIR_LANES_NOT_PSU_COVER'];oldsep=old['AIR_CIRCUIT_FIREWALL_NOT_SAFETY_RATING'];assert abs(bounds(u)[3]-133)<1e-5 and abs(bounds(v)[0]-133)<1e-5;assert abs(u.Volume()+v.Volume()-oldsep.Volume())<1e-5
 return dict(all_pair_intersections_mm3=hits,diameter_mm=D,pitch_along_true_inner_arc_mm=P,vertical_pitch_mm=V,perforations=counts,open_normal_bore_area_mm2={k:n*math.pi*(D/2)**2 for k,n in counts.items()},real_cylindrical_hole_axes=len(actual_faces),maximum_exact_cylinder_surface_area_deviation_mm2=maxdiff,minimum_actual_wall_web_mm=minweb,minimum_actual_wall_web_pair=minpair,exact_neighbor_distance_checks=tested,minimum_tessellated_45_plane_edge_margin_mm=edge_margin,minimum_actual_45_plane_edge_distance_mm=exact_margin,exact_45_plane_distance_checks=plane_tests,removed_actual_wall_volume_mm3=vol,full_shell_volume_delta_mm3=check,default_volume_residual_mm3=check-vol,default_volume_residual_relative=abs(check-vol)/vol,explicit_ocp_integration=precise,volume_relative_acceptance=5e-5,all_hole_inner_exit_probes_clear=True,psu_guide_ends_at_x_mm=133,downstream_separator_keeps_original_volume=True,left_service_axial_approach=service_check,all_grommet_support_contact_mm2=contact,old_right_service_holes_replaced_by_round_vents_only=True,unchanged_old_parts=len(keep),unchanged_old_names=sorted(keep),blocked_candidates=blocked,actual_holes=rows,all_other_faces_closed=True,fabrication_qualified=False,airflow_qualified=False)

def run(out):
 out.mkdir(exist_ok=True,parents=True);p,old,base,rows,blocked=build(out)
 # Export real CAD early, then independent and expensive detailed bore audit.
 path=out/'studio-dock-g4-round-vents-study.step';n,b=export(p,path,'Studio G4 45-degree local-normal staggered round vents');print('exported',n,b,flush=True)
 result=audit(p,old,base,rows,blocked);result.update(step_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),solids=n,bounds_mm=b,source_parent_sha256=hashlib.sha256(PARENT.read_bytes()).hexdigest())
 (out/'studio-dock-g4-round-vents-audit.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items() if k not in ('actual_holes','blocked_candidates','unchanged_old_names')},flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=Path);a=ap.parse_args();run(a.out)
