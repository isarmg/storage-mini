"""Latest user-approved 92mm footless G4: 40 rows, Ø1.5 local-normal bores, tangent to inner floor and lid planes."""
from pathlib import Path
import argparse,hashlib,json,lzma,shutil,tempfile,math,itertools
import cadquery as cq,numpy as np
from dock_g4 import H,profile_solid
from dock_full_face import box,cyl,bounds,overlap,export,colors
from OCP.BRepAdaptor import BRepAdaptor_Surface
from dock_g4_round_vents import curve_side,cut_reference,axis_key,left_service

from dock_g4_integrated_fan_shell import precise_bounds,read
from render_dock_g4_round_vents import mesh,render
PARENT_XZ=H/'cad/studies/studio-dock-g4-full-height-outlet-study.step.xz'
PARENT_SHA='df76581630890a9a7fe0ba5907917b21402b34e69b35384b38f82f98fe1373a1'
D=1.5;P=2.55;V=84.5/39;NROWS=40;END_MARGIN=1.4;FEET=['FOOT_'+str(i) for i in range(1,5)]

def bore(d,r=D/2,inside=4.2,outside=1.0):
 x,y,z=d['center'];nx,ny,_=d['normal'];return cyl(r,inside+outside,x+outside*nx,y+outside*ny,z,(-nx,-ny,0))
def inner_probe(d):
 x,y,z=d['center'];nx,ny,_=d['normal'];return cyl(D/2-.02,.65,x-3.05*nx,y-3.05*ny,z,(-nx,-ny,0))
def actual_axes(g):
 ret={}
 for f in g.Faces():
  if f.geomType()!='CYLINDER':continue
  a=BRepAdaptor_Surface(f.wrapped,True);c=a.Cylinder()
  if abs(c.Radius()-D/2)>1e-5:continue
  loc=c.Axis().Location();v=c.Axis().Direction();side='LEFT' if f.Center().x<100 else 'RIGHT';k=(side,*axis_key(loc.X(),loc.Y(),loc.Z(),v.X(),v.Y()));ret[k]=ret.get(k,0)+f.Area()
 return ret

def parent(native=None):
 if native is not None:
  assert hashlib.sha256(native.read_bytes()).hexdigest()==PARENT_SHA;return read(native)
 with tempfile.TemporaryDirectory() as tmp:
  path=Path(tmp)/'parent.step'
  with lzma.open(PARENT_XZ,'rb') as src,path.open('wb') as dst:shutil.copyfileobj(src,dst)
  assert hashlib.sha256(path.read_bytes()).hexdigest()==PARENT_SHA;return read(path)

def candidates(side):
 xy,tan,norm,_=curve_side(side);_,_,_,arc=curve_side(side,3);rows=[]
 for j in range(NROWS):
  z=11.75+j*V
  for s in np.arange(END_MARGIN+(j%2)*P/2,arc[-1]-END_MARGIN,P):
   q=np.array([np.interp(s,arc,xy[:,i]) for i in (0,1)]);n=np.array([np.interp(s,arc,norm[:,i]) for i in (0,1)]);n/=np.linalg.norm(n);t=np.array([-n[1],n[0]]);a=q-3*n;lo=min(q[1],a[1])-D/2*abs(t[1]);hi=max(q[1],a[1])+D/2*abs(t[1]);lane='SHARED'
   if side=='LEFT':
    # Maintain >1mm conservative projected separation from four original service cutouts.
    if any(hi>lo0-1 and lo<hi0+1 and z+D/2>z0-1 and z-D/2<z1+1 for lo0,hi0,z0,z1 in [(152,180,13.5,31.5),(120,130,16,20.6),(138.5,144.5,14.5,20.5),(145.2,151.2,14.5,20.5)]):continue
    if hi<60.3:lane='PSU'
    elif lo>63.7:lane='COND'
    else:continue
   rows.append(dict(side=side,lane=lane,row=j,s_mm=float(s),center=[float(q[0]),float(q[1]),float(z)],normal=[float(n[0]),float(n[1]),0.],inner_arc_limits=[float(s-END_MARGIN),float(arc[-1]-s-END_MARGIN)]))
 return rows

def plan(old,out):
 assert all(k in old for k in FEET);p={n:g for n,g in old.items() if n not in FEET};base=cut_reference();obs={n:g for n,g in p.items() if n!='CASE_G4'};obb={n:bounds(g) for n,g in obs.items()};rows=[];blocked=[]
 for side in ('LEFT','RIGHT'):
  for d in candidates(side):
   q=inner_probe(d);qb=bounds(q);h={n:round(v,7) for n,g in obs.items() if all(qb[i+3]>obb[n][i] and obb[n][i+3]>qb[i] for i in range(3)) and (v:=overlap(q,g))>.0005}
   if h:blocked.append({**d,'obstructions_mm3':h});continue
   rows.append(d)
 (out/'tangent-15mm-40rows-layout.json').write_text(json.dumps({'accepted':rows,'blocked':blocked},indent=2)+'\n');print('candidate accepted',len(rows),'blocked',len(blocked),flush=True)
 return p,base,rows,blocked

def build(old,out):
 p,base,rows,blocked=plan(old,out)
 # Build side bands with process seams precisely BETWEEN rows, never through a hole and never across the curved/flat tangent merge.
 # This removes artificial split cylinder faces which made the previous many-piece fuzzy join invalid.
 checkpoint=out/'native-brep-checkpoint';checkpoint.mkdir(exist_ok=True)
 middle=base.intersect(box(30,-1,-1,170,201,101)).clean();middle.exportBrep(str(checkpoint/'middle.brep'))
 zcuts=[7.9,*[11.75+(j+.5)*V for j in range(4,NROWS-1,5)],97.1]
 sides={}
 for side,x0,x1 in [('LEFT',-1,30),('RIGHT',170,201)]:
  cutters=[bore(d) for d in rows if d['side']==side];cb=[bounds(c) for c in cutters];parts=[]
  for k,(z0,z1) in enumerate(zip(zcuts,zcuts[1:])):
   slab=base.intersect(box(x0,-1,z0,x1,201,z1)).clean();cs=[c for c,b in zip(cutters,cb) if b[2]<z1 and b[5]>z0]
   if cs:slab=slab.cut(*cs,tol=1e-7)
   # Isolated exactly-positioned flat-wall bore: OCC simultaneous tangent booleans omitted this one center.
   if side=='LEFT' and k==0:
    yy=150.8409043932056;probe=cq.Vector(1.5,yy,11.75)
    if slab.isInside(probe):
     patch=cq.Solid.makeCylinder(D/2,5.2,cq.Vector(-1,yy,11.75),cq.Vector(1,0,0));slab=slab.cut(patch)
     assert not slab.isInside(probe)
   # Do NOT call clean on the perforated band: exact tangency and small radii caused proven invalid domain merging.
   if not slab.isValid():
    v0=slab.Volume();rep=slab.fix();assert rep.isValid() and abs(rep.Volume()-v0)<.001;slab=rep
   assert slab.isValid() and len(slab.Solids())==1,(side,k,'band invalid');slab.exportBrep(str(checkpoint/f'{side}-{k}.brep'));parts.append(slab);print('no-hole seam side band',side,k,len(cs),flush=True)
  # Pairwise joins with exact matching planar boundaries. Do not globally fuzzy-fuse all parts or simplify a tangent edge unless validity survives.
  stage=0
  while len(parts)>1:
   nxt=[]
   for k in range(0,len(parts),2):
    if k+1>=len(parts):nxt.append(parts[k]);continue
    joined=parts[k].fuse(parts[k+1]);print('exact join',side,stage,k,'solids',len(joined.Solids()),'valid',joined.isValid(),flush=True)
    if not joined.isValid() or len(joined.Solids())!=1:
     repaired=joined.fix();print('native topology fix',side,stage,k,'solids',len(repaired.Solids()),'valid',repaired.isValid(),flush=True);joined=repaired
    assert len(joined.Solids())==1 and joined.isValid();joined.exportBrep(str(checkpoint/f'{side}-join-{stage}-{k}.brep'));nxt.append(joined)
   parts=nxt;stage+=1
  sides[side]=parts[0];parts[0].exportBrep(str(checkpoint/f'{side}-whole.brep'))
 case=middle.fuse(sides['LEFT']);print('left middle exact',len(case.Solids()),case.isValid(),flush=True)
 if not case.isValid() or len(case.Solids())!=1:case=case.fix()
 assert len(case.Solids())==1 and case.isValid();case=case.fuse(sides['RIGHT']);print('full exact',len(case.Solids()),case.isValid(),flush=True)
 if not case.isValid() or len(case.Solids())!=1:case=case.fix()
 assert case.isValid() and len(case.Solids())==1;case.exportBrep(str(checkpoint/'complete-shell.brep'));p['CASE_G4']=case;print('one complete valid shell',flush=True)

 return p,rows,blocked

def views(p,out,crop_only=False):
 for side,(x0,x1,az) in {'left':(-1,30,180),'right':(170,201,0)}.items():
  for label,z0,z1,org in [('top',92,100.1,96),('bottom',7.9,16,12)]:
   clip=box(x0,-1,z0,x1,201,z1);q=p['CASE_G4'].intersect(clip);lid={k:p[k].intersect(clip) for k in ('LIFT_OFF_G4_FRAME','TOP_SSD_CONTACT')};m=mesh({'CASE_G4':q,**lid});render(m,az,0,(),5,(100,100,org),w=1220,h=180).save(out/f'dock-g4-tangent-15mm-40rows-{side}-{label}-crop.png')
  if not crop_only:
   clip=box(x0,-1,-1,x1,201,101);q=p['CASE_G4'].intersect(clip);lid={k:p[k].intersect(clip) for k in ('LIFT_OFF_G4_FRAME','TOP_SSD_CONTACT')};m=mesh({'CASE_G4':q,**lid});render(m,az,0,(),5,(100,100,54),w=1220,h=650).save(out/f'dock-g4-tangent-15mm-40rows-{side}.png')
 if not crop_only:
  q=p['CASE_G4'].intersect(box(-1,-1,8,201,201,11));render(mesh({'CASE_G4':q}),-90,-90,(),4.1,(100,100,54),w=1220,h=1000).save(out/'dock-g4-tangent-15mm-40rows-bottom.png')
 print('actual crop/full views',crop_only,flush=True)

def verify_extended(p,old,rows,blocked):
 n=sum(len(g.Solids()) for g in p.values());assert n==93 and all(g.isValid() for g in p.values());assert set(old)-set(p)==set(FEET) and not set(p)-set(old)
 base=cut_reference();hits={};unchanged={}
 for k in set(p)-{'CASE_G4'}:
  a,b=p[k],old[k];delta=max(abs(x-y) for x,y in zip(precise_bounds(a),precise_bounds(b)));v=abs(a.Volume()-b.Volume());assert delta<1e-5 and v<.01,(k,delta,v);unchanged[k]={'max_bbox_delta_mm':delta,'volume_delta_mm3':v}
 for (n1,g),(n2,h) in itertools.combinations(p.items(),2):
  A=base if n1=='CASE_G4' else g;B=base if n2=='CASE_G4' else h;v=overlap(A,B)
  if v>.001 and 'CASE_G4' in (n1,n2):v=overlap(g,h)
  if v>.001:hits[n1+'/'+n2]=round(v,8)
 assert not hits,hits;print('retained',len(unchanged),'zero collisions',flush=True)
 floor=profile_solid(0,8,11);actual_floor=p['CASE_G4'].intersect(box(-1,-1,8,201,201,11));assert abs(actual_floor.Volume(1e-8)-floor.Volume(1e-8))<.001
 actual=actual_axes(p['CASE_G4']);assert len(actual)==len(rows)
 obs={n:g for n,g in p.items() if n!='CASE_G4'};obb={n:bounds(g) for n,g in obs.items()};parts=[];used=set();vol=0;area_delta=0;bottom=[];top=[];refs={};service,_=left_service();service_bounds=[bounds(g) for g in service]
 for i,d in enumerate(rows):
  x,y,z=d['center'];nx,ny,_=d['normal']
  # Exact true vertical extrusion: an interior bore at an identical inner-arc X/Y address is a translation of the Z50 reference.
  # Top/bottom rows use their actual Z (explicit exact tangency). Verify each individual bore does not overlap service subtraction first.
  q0=bore(d);qb=bounds(q0)
  assert all(overlap(q0,h)<1e-6 for h,hb in zip(service,service_bounds) if all(qb[k+3]>hb[k] and hb[k+3]>qb[k] for k in range(3))),('service overlap',i)
  ref_z=50.
  cache=(d['side'],round(d['s_mm'],7),ref_z)
  if cache not in refs:
   d0=dict(d);d0['center']=[x,y,ref_z]
   gg=cyl_local(d0) if abs(ny)<1e-10 and 50.183<y<149.817 else bore(d0).intersect(base)
   fs=actual_axes(gg);assert len(fs)==1;kk,a=next(iter(fs.items()));refs[cache]=(gg,kk,a,gg.Volume())
  gg,kk,a,v=refs[cache];g=gg if ref_z==z else gg.translate((0,0,z-ref_z));vol+=v;parts.append(g)
  key=(*kk[:-1],round(z,5))
  if key not in actual:
   alt=min(actual,key=lambda q:max(abs(x-y) for x,y in zip(key[1:],q[1:])) if q[0]==key[0] else 1e9);assert max(abs(x-y) for x,y in zip(key[1:],alt[1:]))<5e-5;key=alt
  assert key not in used;used.add(key);delta=abs(actual[key]-a);area_delta=max(area_delta,delta);assert delta<.001,(i,delta)
  q=inner_probe(d);qb=bounds(q);assert all(overlap(q,h)<.0005 for n,h in obs.items() if all(qb[k+3]>obb[n][k] and obb[n][k+3]>qb[k] for k in range(3)))
  if d['row']==0:bottom.append(precise_bounds(g)[2]);assert abs(bottom[-1]-11)<1e-5
  if d['row']==NROWS-1:top.append(precise_bounds(g)[5]);assert abs(top[-1]-97)<1e-5
  if i%500==0:print('real cylinder axes verified',i,flush=True)
 assert len(used)==len(actual)
 # Right and left true constant extrusion; translate identical horizontal addresses & relative vertical positions.
 # Port clearance and exact cylinder face area checks above ensure no bore is clipped by service aperture, including bottom/top edge cases.
 unique={};pairs=0
 for i,d in enumerate(rows):
  for j,e in enumerate(rows[i+1:],i+1):
   if d['side']!=e['side'] or abs(d['s_mm']-e['s_mm'])>P*1.2 or abs(d['center'][2]-e['center'][2])>V*1.2:continue
   pairs+=1;k=(d['side'],round(d['s_mm'],6),round(e['s_mm'],6),round(e['center'][2]-d['center'][2],6));unique[k]=(i,j)
 mind=min(parts[i].distance(parts[j]) for i,j in unique.values());assert mind>=1.0,mind
 def plane(a,b):return cq.Face.makeFromWires(cq.Wire.makePolygon([cq.Vector(*q) for q in [(a[0],a[1],-10),(b[0],b[1],-10),(b[0],b[1],110),(a[0],a[1],110),(a[0],a[1],-10)]]))
 f=[plane((-50,-50),(250,250)),plane((-50,250),(250,-50))];edge={};edge_checks=0
 for i,d in enumerate(rows):
  if min(d['inner_arc_limits'])>10:continue
  edge_checks+=2;edge[(d['side'],round(d['s_mm'],6))]=i
 emin=1e9;signed=1e9
 for i in edge.values():
  d=rows[i];g=parts[i];v,_=g.tessellate(.01,.03);pts=np.array([(q.x,q.y,q.z) for q in v]);A=pts[:,1]-pts[:,0] if d['side']=='LEFT' else pts[:,1]+pts[:,0]-200;B=200-pts[:,0]-pts[:,1] if d['side']=='LEFT' else pts[:,0]-pts[:,1];signed=min(signed,float(A.min()/math.sqrt(2)),float(B.min()/math.sqrt(2)))
  for q in f:emin=min(emin,g.distance(q))
 assert emin>.2 and signed>.2
 vol_delta=base.Volume(1e-7)-p['CASE_G4'].Volume(1e-7);assert abs(vol_delta-vol)/vol<5e-5,(vol_delta,vol)
 b=precise_bounds(cq.Compound.makeCompound(list(p.values())));assert max(abs(x-y) for x,y in zip(b,[0,0,8,200,200,100]))<1e-5
 counts={side:sum(d['side']==side for d in rows) for side in ('LEFT','RIGHT')};rc={side:{str(j):sum(d['side']==side and d['row']==j for d in rows) for j in range(NROWS)} for side in counts}
 return dict(parent_step_sha256=PARENT_SHA,solids=n,removed_feet=FEET,full_closed_floor_volume_mm3=actual_floor.Volume(1e-7),closed_floor_matches_true_3mm_reference=True,unchanged_device_components=unchanged,all_pair_intersections_mm3=hits,diameter_mm=D,inner_arc_pitch_mm=P,vertical_pitch_mm=V,rows_per_side=NROWS,row_counts=rc,hole_counts=counts,total_holes=len(rows),normal_open_area_mm2={s:v*math.pi*(D/2)**2 for s,v in counts.items()},blocked_candidates=blocked,all_hole_inner_exit_probes_clear=True,exact_cylindrical_face_area_max_delta_mm2=area_delta,reference_exact_vertical_translation_classes=len(refs),all_holes_verified_against_service_cutouts=True,neighbor_pairs_all_covered=pairs,neighbor_translation_classes=len(unique),minimum_exact_wall_web_mm=mind,exact_45_plane_checks_covered=edge_checks,exact_45_plane_translation_classes=len(edge)*2,minimum_exact_45_edge_mm=emin,minimum_signed_45_edge_mm=signed,bottom_tangent_bores=len(bottom),top_tangent_bores=len(top),bottom_actual_Z_extents_mm=[min(bottom),max(bottom)],top_actual_Z_extents_mm=[min(top),max(top)],bottom_inner_plane_Z_mm=11,top_inner_plane_Z_mm=97,nominal_zero_edge_clearance_not_manufacturing_qualified=True,per_hole_removed_sum_mm3=vol,high_precision_whole_shell_removed_volume_mm3=vol_delta,bounds_mm=b,physical_dimensions_mm=[200,200,92],airflow_qualified=False,fabrication_qualified=False)

def cyl_local(d):
 from dock_full_face import cyl
 x,y,z=d['center'];nx,ny,_=d['normal'];return cyl(D/2,3,x,y,z,(-nx,0,0))

def read_native(path):
 if path.suffix.lower()=='.xbf':
  a=cq.Assembly.load(str(path),'XBF');return {n:o.obj.moved(o.loc) for n,o in a.objects.items() if o.obj is not None}
 return read(path)

def export_native(p,path):
 asm=cq.Assembly(name='G4_200x200x92_40rows_d15_tangent')
 for k,g in p.items():asm.add(g,name=k,color=cq.Color(*colors(k)))
 asm.export(str(path),exportType='XBF');return read_native(path)

def verify(p,old,rows,blocked):
 # Direct native geometry gate. No reboolean reference near exact tangency.
 from collections import defaultdict,Counter
 assert set(old)-set(p)==set(FEET) and not set(p)-set(old)
 assert sum(len(g.Solids()) for g in p.values())==93 and all(g.isValid() for g in p.values())
 changed={};unchanged={}
 for k in set(p)-{'CASE_G4'}:
  g,h=p[k],old[k];db=max(abs(x-y) for x,y in zip(precise_bounds(g),precise_bounds(h)));dv=abs(g.Volume()-h.Volume());da=abs(g.Area()-h.Area());assert db<1e-5 and dv<.01 and da<.01,(k,db,dv,da);unchanged[k]={'bbox_delta_mm':db,'volume_delta_mm3':dv,'area_delta_mm2':da}
 c=p['CASE_G4'];base=cut_reference();hits={}
 for (n,g),(m,h) in itertools.combinations(p.items(),2):
  a=base if n=='CASE_G4' else g;b=base if m=='CASE_G4' else h;v=overlap(a,b)
  if v>.001 and 'CASE_G4' in (n,m):v=overlap(g,h)
  if v>.001:hits[n+'/'+m]=v
 assert not hits;print('93 valid; 92 retained; zero physical intersections',flush=True)
 floor=profile_solid(0,8,11);af=c.intersect(box(-1,-1,8,201,201,11));bf=c.intersect(box(-1,-1,8,201,201,10.9999));dv=af.Volume(1e-8)-floor.Volume(1e-8);db=bf.Volume(1e-8)-profile_solid(0,8,10.9999).Volume(1e-8);assert af.isValid() and bf.isValid() and len(af.Solids())==1 and abs(dv)<.001 and abs(db)<.001
 groups=defaultdict(list)
 for f in c.Faces():
  if f.geomType()!='CYLINDER':continue
  cy=BRepAdaptor_Surface(f.wrapped,True).Cylinder()
  if abs(cy.Radius()-D/2)>1e-5:continue
  loc=cy.Axis().Location();v=cy.Axis().Direction();k=('LEFT' if f.Center().x<100 else 'RIGHT',*axis_key(loc.X(),loc.Y(),loc.Z(),v.X(),v.Y()));groups[k].append(f)
 expected={(r['side'],*axis_key(*r['center'],*r['normal'][:2])):r for r in rows};assert len(expected)==len(rows)==5348 and set(expected)==set(groups)
 amin,amax=1e9,0.;zmin,zmax=1e9,-1e9
 for key,rr in expected.items():
  fs=groups[key];area=sum(f.Area() for f in fs);amin=min(amin,area);amax=max(amax,area);assert 14.13<area<14.15,(key,area)
  boxes=[precise_bounds(f) for f in fs];lo=min(b[2] for b in boxes);hi=max(b[5] for b in boxes);z=rr['center'][2];assert abs(lo-(z-D/2))<1e-5 and abs(hi-(z+D/2))<1e-5,(key,lo,hi);zmin=min(zmin,lo);zmax=max(zmax,hi)
 counts=Counter(r['side'] for r in rows);b=precise_bounds(cq.Compound.makeCompound(list(p.values())));assert max(abs(x-y) for x,y in zip(b,[0,0,8,200,200,100]))<1e-5
 # Verify exact minimum separation on actual of adjacent pore face pairs up to proven vertical translation equivalence.
 # Each side is a vertically extruded G4 wall. There is no bore/service clipping (plan() conservatively excludes apertures).
 # Retain a representative actual BRep pair at each horizontal address pair and relative row distance.
 pairs=0;unique={};keyorder=list(expected)
 for i,d in enumerate(rows):
  for j,e in enumerate(rows[i+1:],i+1):
   if d['side']!=e['side'] or abs(d['s_mm']-e['s_mm'])>P*1.2 or abs(d['center'][2]-e['center'][2])>V*1.2:continue
   pairs+=1;k=(d['side'],round(d['s_mm'],6),round(e['s_mm'],6),round(e['center'][2]-d['center'][2],6));unique[k]=(i,j)
 actual_shapes=[cq.Compound.makeCompound(groups[(d['side'],*axis_key(*d['center'],*d['normal'][:2]))]) for d in rows]
 mind=min(actual_shapes[i].distance(actual_shapes[j]) for i,j in unique.values());assert mind>=1.0,mind
 print('all axes, 40 rows, min actual cylinder face separation',mind,flush=True)
 return dict(parent_step_sha256=PARENT_SHA,solids=93,removed_feet=FEET,unchanged_device_components=unchanged,all_pair_intersections_mm3=hits,full_closed_floor_volume_mm3=af.Volume(1e-8),floor_integral_delta_mm3=dv,floor_below_tangent_integral_delta_mm3=db,diameter_mm=D,inner_arc_pitch_mm=P,vertical_pitch_mm=V,rows_per_side=NROWS,hole_counts=dict(counts),total_holes=len(rows),normal_open_area_mm2={k:v*math.pi*(D/2)**2 for k,v in counts.items()},blocked_candidates=blocked,actual_bore_axis_keys_exact=True,geometric_cylindrical_face_area_min_mm2=amin,geometric_cylindrical_face_area_max_mm2=amax,actual_bore_z_extents_mm=[zmin,zmax],neighbor_pairs_all_covered=pairs,neighbor_translation_classes=len(unique),minimum_actual_cylinder_face_separation_mm=mind,bounds_mm=b,physical_dimensions_mm=[200,200,92],nominal_zero_edge_clearance_not_manufacturing_qualified=True,extended_exit_area_and_integral_gate_qualified=False,airflow_qualified=False,fabrication_qualified=False)

def run(out,native=None):
 out.mkdir(exist_ok=True,parents=True);old=parent(native);p,rows,blocked=build(old,out);f=out/'studio-dock-g4-tangent-15mm-40rows-study.xbf';q=export_native(p,f);r=verify(q,old,rows,blocked);r['native_xbf_sha256']=hashlib.sha256(f.read_bytes()).hexdigest();(out/'studio-dock-g4-tangent-15mm-40rows-audit.json').write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--parent-step',type=Path);ap.add_argument('--plan-only',action='store_true');a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True)
 if a.plan_only:plan(parent(a.parent_step),a.out)
 else:run(a.out,a.parent_step)
