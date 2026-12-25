"""Latest G4: no-slot single three-bore fan housing and full-height round outlet; preserve exact left parent shell."""
from pathlib import Path
import argparse,math,json,itertools,hashlib,copy
import cadquery as cq,numpy as np
from OCP.BRepAdaptor import BRepAdaptor_Surface
from dock_g4 import H,profile_solid
from dock_full_face import box,cyl,overlap,bounds,export
from dock_g4_round_vents import D,P,V,curve_side,bore,inner_probe,cut_reference,axis_key
from dock_g4_integrated_fan_shell import parent,model,read,precise_bounds,NAME,FANS,CENTERS,housing_views,display,PARENT_SHA
from render_dock_g4_round_vents import render
LEFT_LAYOUT=H/'reports/round-vent-layout-initial.json'

def rows_right():
 xy,tan,norm,outer_arc=curve_side('RIGHT');_,_,_,arc=curve_side('RIGHT',3);rows=[]
 for j,z in enumerate(np.arange(14.5,93.5,V)):
  for s in np.arange(1.65+(j%2)*P/2,arc[-1]-1.65,P):
   q=np.array([np.interp(s,arc,xy[:,i]) for i in (0,1)]);n=np.array([np.interp(s,arc,norm[:,i]) for i in (0,1)]);n/=np.linalg.norm(n)
   rows.append(dict(side='RIGHT',lane='SHARED',row=j,s_mm=float(s),center=[float(q[0]),float(q[1]),float(z)],normal=[float(n[0]),float(n[1]),0.],inner_arc_limits=[float(s-1.65),float(arc[-1]-s-1.65)]))
 return rows

def actual_axes(g):
 ret={}
 for f in g.Faces():
  if f.geomType()!='CYLINDER':continue
  a=BRepAdaptor_Surface(f.wrapped,True);c=a.Cylinder()
  if abs(c.Radius()-D/2)>1e-5:continue
  loc=c.Axis().Location();v=c.Axis().Direction();side='LEFT' if f.Center().x<100 else 'RIGHT';k=(side,*axis_key(loc.X(),loc.Y(),loc.Z(),v.X(),v.Y()));ret[k]=ret.get(k,0)+f.Area()
 return ret

def build(old,out):
 p=model(old);base=cut_reference();left=old['CASE_G4'].intersect(box(-1,-1,-1,170,201,101)).clean();assert left.isValid()
 obs={n:g for n,g in p.items() if n!='CASE_G4'};obs_bounds={n:bounds(g) for n,g in obs.items()};accepted=[];blocked=[]
 for d in rows_right():
  q=inner_probe(d);qb=bounds(q);h={n:round(v,7) for n,g in obs.items() if all(qb[i+3]>obs_bounds[n][i] and obs_bounds[n][i+3]>qb[i] for i in range(3)) and (v:=overlap(q,g))>.0005}
  if h:blocked.append({**d,'obstructions_mm3':h});continue
  accepted.append(d)
 old_left=[d for d in json.loads(LEFT_LAYOUT.read_text())['accepted'] if d['side']=='LEFT'];assert len(old_left)==1467
 (out/'full-height-outlet-layout.json').write_text(json.dumps({'left_preserved':old_left,'right_accepted':accepted,'right_blocked':blocked},indent=2)+'\n');print('full-height right candidate',len(accepted),'blocked',len(blocked),'old left',len(old_left),flush=True)
 xy,_,_,_=curve_side('RIGHT');ylo=float(xy[12000,1]);yhi=float(xy[24000,1]);pieces=[]
 for name,y0,y1 in [('RB',-1,ylo),('RF',ylo,yhi),('RT',yhi,201)]:
  cutters=[bore(d) for d in accepted if y0-D/2-4<d['center'][1]<y1+D/2+4]
  for k,(z0,z1) in enumerate([(7.9,33),(33,55),(55,77),(77,97.1)]):
   slab=base.intersect(box(170,y0,z0,201,y1,z1)).clean();cs=[q for q in cutters if bounds(q)[2]<z1 and bounds(q)[5]>z0]
   if cs:slab=slab.cut(*cs,tol=1e-7).clean()
   assert slab.isValid();pieces.append(slab);print('right zone',name,k,len(cs),flush=True)
 right=pieces[0].fuse(*pieces[1:],tol=1e-7).clean();assert len(right.Solids())==1 and right.isValid();shell=left.fuse(right,tol=1e-7).clean();assert len(shell.Solids())==1 and shell.isValid();p['CASE_G4']=shell;print('one valid complete shell',flush=True)
 return p,old_left,accepted,blocked

def preview(p,out):
 # Actual shell and cutaway made from the same verified BRep, not a texture.
 q=dict(p);q['CASE_G4']=p['CASE_G4'].intersect(box(-1,-1,-1,201,201,11));render(display(q),140,36,('LIFT_OFF','TOP_SSD_CONTACT'),3.8,(100,100,48)).save(out/'dock-g4-full-height-outlet-internal.png')
 # right view first: real wall with all holes, full assembly retained.
 m=display(p);render(m,0,0,(),5.0,(100,100,50),w=1220,h=650).save(out/'dock-g4-full-height-outlet-right.png');print('right actual view completed',flush=True)
 wall_only(p,out)
 render(m,180,0,(),5.0,(100,100,50),w=1220,h=650).save(out/'dock-g4-full-height-outlet-left.png')
 render(m,-38,30,(),4.1,(100,100,49)).save(out/'dock-g4-full-height-outlet-iso.png');housing_views(out)

def wall_only(p,out):
 # Actual geometry display cut: isolate right wall BRep (left and all interior parts hidden), no false holes.
 r=p['CASE_G4'].intersect(box(170,-1,-1,201,201,101));render(display({'CASE_G4':r}),0,0,(),5.0,(100,100,50),w=1220,h=650).save(out/'dock-g4-full-height-outlet-right-wall-only.png')

def verify(p,old,L,R,blocked):
 n=sum(len(g.Solids()) for g in p.values());assert n==97 and all(g.isValid() for g in p.values());assert set(p)-set(old)=={NAME} and set(old)-set(p)==set(FANS)
 base=cut_reference();hits={}
 for (n1,g),(n2,h) in itertools.combinations(p.items(),2):
  A=base if n1=='CASE_G4' else g;B=base if n2=='CASE_G4' else h;v=overlap(A,B)
  if v>.001 and 'CASE_G4' in (n1,n2):v=overlap(g,h)
  if v>.001:hits[n1+'/'+n2]=round(v,8)
 assert not hits,hits
 unchanged={}
 for k in set(p)&set(old)-{'CASE_G4'}:
  if k=='CASE_G4':continue
  a,b=p[k],old[k];delta=max(abs(x-y) for x,y in zip(precise_bounds(a),precise_bounds(b)));v=abs(a.Volume()-b.Volume());assert delta<1e-5 and v<.01,(k,delta,v);unchanged[k]={'max_bbox_delta_mm':delta,'volume_delta_mm3':v}
 print('unchanged',len(unchanged),'collision',hits,flush=True)
 oldholes=actual_axes(old['CASE_G4']);newholes=actual_axes(p['CASE_G4']);oldL={k:v for k,v in oldholes.items() if k[0]=='LEFT'};newL={k:v for k,v in newholes.items() if k[0]=='LEFT'};assert len(oldL)==len(newL)==len(L)==1467 and set(oldL)==set(newL);left_delta=max(abs(oldL[k]-newL[k]) for k in oldL);assert left_delta<.001
 actualR={k:v for k,v in newholes.items() if k[0]=='RIGHT'};assert len(actualR)==len(R)
 parts=[];vol=0;used=set();max_area=0;obs={n:g for n,g in p.items() if n!='CASE_G4'};obs_bounds={n:bounds(g) for n,g in obs.items()}
 for i,d in enumerate(R):
  x,y,z=d['center'];nx,ny,_=d['normal'];g=cyl(D/2,3,x,y,z,(-nx,0,0)) if abs(ny)<1e-10 and 50.183<y<149.817 else bore(d).intersect(base);assert g.Volume()>math.pi*2.8;vol+=g.Volume();parts.append(g)
  fs=actual_axes(g);assert len(fs)==1;key,value=next(iter(fs.items()))
  if key not in actualR:
   alt=min(actualR,key=lambda q:max(abs(a-b) for a,b in zip(key[1:],q[1:])));assert max(abs(a-b) for a,b in zip(key[1:],alt[1:]))<5e-5;key=alt
  diff=abs(actualR[key]-value);max_area=max(max_area,diff);assert diff<.001 and key not in used;used.add(key)
  q=inner_probe(d);qb=bounds(q);assert all(overlap(q,h)<.0005 for n,h in obs.items() if all(qb[k+3]>obs_bounds[n][k] and obs_bounds[n][k+3]>qb[k] for k in range(3)))
  if i%250==0:print('right real bore axis',i,flush=True)
 assert len(used)==len(actualR)
 # Right wall is the exact same vertically extruded G4 shape throughout all accepted Z rows, with NO service cutouts.
 # Group ALL nearest-neighbor pairs by true inner-arc addresses and relative Z offset, so equal geometry differs by vertical translation alone.
 pairs=0;unique={}
 for i,d in enumerate(R):
  for j,e in enumerate(R[i+1:],i+1):
   if abs(d['s_mm']-e['s_mm'])>P*1.2 or abs(d['center'][2]-e['center'][2])>V*1.2:continue
   pairs+=1;k=(round(d['s_mm'],6),round(e['s_mm'],6),round(e['center'][2]-d['center'][2],6));unique[k]=(i,j)
 minweb=1e9
 for i,j in unique.values():minweb=min(minweb,parts[i].distance(parts[j]))
 assert minweb>=1.0,minweb
 # All 45° edge candidates by vertical translational equivalence. Exact signed edge and nearest plane geometry, no copied previous value.
 def plane(a,b):return cq.Face.makeFromWires(cq.Wire.makePolygon([cq.Vector(*q) for q in [(a[0],a[1],-10),(b[0],b[1],-10),(b[0],b[1],110),(a[0],a[1],110),(a[0],a[1],-10)]]))
 planes=[plane((-50,-50),(250,250)),plane((-50,250),(250,-50))];edge={};edge_total=0
 for i,d in enumerate(R):
  if min(d['inner_arc_limits'])>10:continue
  edge_total+=2;edge[round(d['s_mm'],6)]=i
 m=1e9;signed=1e9
 for i in edge.values():
  g=parts[i];v,_=g.tessellate(.01,.03);pts=np.array([(q.x,q.y,q.z) for q in v]);signed=min(signed,float((pts[:,0]+pts[:,1]-200).min()/math.sqrt(2)),float((pts[:,0]-pts[:,1]).min()/math.sqrt(2)))
  for f in planes:m=min(m,g.distance(f))
 assert m>.2 and signed>.2
 # Verify actual new housing geometric bounds, three same diameter bores, no old free slot; original fins and PSU guide unchanged.
 g=p[NAME];assert len(g.Solids())==1;assert max(abs(a-b) for a,b in zip(precise_bounds(g),[133,14,34,171,194,94]))<1e-5
 for y in CENTERS:assert overlap(cyl(27.5,38,133,y,64,(1,0,0)),g)<.001
 assert abs(g.Volume()-(180*60-3*math.pi*27.5**2)*38)<.001
 assert abs(precise_bounds(p['PSU_INLET_GUIDE_ENDS_AT_FAN_X133'])[3]-133)<1e-5
 # High precision check right-only volume difference from a reference with no cuts; all other left geometry retained and audited.
 right_ref=base.intersect(box(170,-1,-1,201,201,101));right_actual=p['CASE_G4'].intersect(box(170,-1,-1,201,201,101));delta=right_ref.Volume(1e-6)-right_actual.Volume(1e-6);assert abs(delta-vol)/vol<5e-5,(delta,vol)
 # Lower zone geometric bores are OPEN; no claim these all contribute to fin heat rejection in shared cavity.
 lower=[]
 for d in R:
  x,y,z=d['center'];threshold=42 if y<48 else (36 if y<72 else 34)
  if z-D/2<threshold:lower.append(d)
 b=precise_bounds(cq.Compound.makeCompound(list(p.values())));assert max(abs(a-bb) for a,bb in zip(b,[0,0,0,200,200,100]))<1e-5
 return dict(solids=n,all_pair_intersections_mm3=hits,unchanged_other_components=unchanged,left_holes_unchanged=len(L),left_max_exact_cylinder_area_delta_mm2=left_delta,right_full_height_geometric_bores=len(R),right_blocked_candidates=blocked,right_normal_open_area_mm2=len(R)*math.pi,left_normal_open_area_mm2=len(L)*math.pi,right_low_bores_at_or_below_old_fin_band=len(lower),right_low_normal_open_area_mm2=len(lower)*math.pi,all_right_open_exit_probes=True,right_max_cylindrical_face_area_delta_mm2=max_area,right_actual_neighbor_pairs_covered=pairs,right_translation_equivalent_exact_pair_classes=len(unique),right_min_exact_web_mm=minweb,right_exact_45_plane_checks_covered=edge_total,right_45_plane_translation_classes=len(edge)*2,right_min_exact_45_edge_mm=m,right_min_signed_tessellated_45_edge_mm=signed,right_reference_bore_sum_mm3=vol,right_precise_shell_volume_delta_mm3=delta,original_6mm_fan_slot_removed=True,fan_housing_native_solids=1,fan_housing_dimensions_mm=[38,180,60],fan_centers_y_mm=list(CENTERS),first_fan_shift_y_mm=6,PSU_first_aperture_Y_extent=[16.5,71.5],PSU_fin_Y_extent=[15,70],old_first_fan_y_coverage_mm=50.5,new_first_fan_y_coverage_mm=53.5,PSU_guide_end_X=133,all_left_ports_preserved=True,no_indicator_light_existing_model=True,shared_flow_path=True,airflow_qualified=False,heat_transfer_effective_bore_count_not_measured=True,fabrication_qualified=False,bounds_mm=b)

def run(out):
 out.mkdir(exist_ok=True,parents=True);old=parent();p,L,R,B=build(old,out);step=out/'studio-dock-g4-full-height-outlet-study.step';n,b=export(p,step,'G4 full-height right round vents and contiguous three fan bore concept');assert n==97;print('exported actual STEP',n,b,flush=True);preview(p,out);r=verify(read(step),parent(),L,R,B);r.update(parent_step_sha256=PARENT_SHA,step_sha256=hashlib.sha256(step.read_bytes()).hexdigest());(out/'studio-dock-g4-full-height-outlet-audit.json').write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k not in ('unchanged_other_components','right_blocked_candidates')},flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();run(a.out)
