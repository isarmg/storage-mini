"""One maximal connected planar copper frame per 4mm storage bay.

Input: exact BTB30 native local STEP and partial power STEP from immutable archive.
Copper 3.8mm + nominal 0.10mm PCM on each face.
The conservative XY keepout includes the entire bay's component/cable envelope;
maximum is relative to that fixed planar envelope, not an unconstrained 3D shape.
"""
import cadquery as cq,math,json,hashlib,tempfile,zipfile
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parents[2]
ARCH=H.parent/'BTB30-CAD.zip'
NAMES=['BTB30-122-VC-three-bridge-stack.step','BTB30-front-power-corridors-partial.step']
SHA=['613825ff9ac1298b75ab2fd5a7d28b4c145220838403a78afe337369eba488e6','8f19fde5ebb8e6c061f2bcbf3d501f8a2ec8e940791ec2e19aeb61fe67ae7e06']
V=cq.Vector
CLEAR=.5
def geom(a,n):q=a.objects[n];return q.obj.moved(q.loc)
def B(x0,y0,x1,y1,z,h):return cq.Solid.makeBox(x1-x0,y1-y0,h,V(x0,y0,z))
def face_top(q):return max((f for f in q.Faces() if f.geomType()=='PLANE' and abs(f.normalAt().z)>.99),key=lambda f:(f.Center().z,f.Area()))
def bbox(q):b=q.BoundingBox();return [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
def gap(a,b):return round(a.distance(b),6)
def lower_bound(a,b):
 A=bbox(a);B=bbox(b)
 return math.sqrt(sum(max(0,A[i]-B[i+3],B[i]-A[i+3])**2 for i in range(3)))
def overlap(a,b):
 if lower_bound(a,b)>1e-6:return 0.
 return round(a.intersect(b).Volume(),6)
def mm(x):return round(x,6)
def wireface(w):return cq.Face.makeFromWires(w)
def planar_solid(w,z,h):
 p=w.translate(V(0,0,z-w.Center().z));return cq.Solid.extrudeLinear(p,[],V(0,0,h))
def main():
 with tempfile.TemporaryDirectory() as t:
  with zipfile.ZipFile(ARCH) as q:
   for name,d in zip(NAMES,SHA):
    p=Path(t)/name;p.write_bytes(q.read(name));assert hashlib.sha256(p.read_bytes()).hexdigest()==d
  print('source digests verified',flush=True)
  a=cq.Assembly.importStep(str(Path(t)/NAMES[0]));p=cq.Assembly.importStep(str(Path(t)/NAMES[1]))
 old=[geom(a,'copper_independent_bridge_'+str(i)) for i in (1,2,3)]
 vc=[geom(a,'VC_nominal_'+str(i)) for i in (1,2,3)]
 shell=cq.importers.importStep(str(R/'mechanical/enclosure/P7/SM128-A24-flush-inward-fit-study.step')).solids().vals()[0]
 # Actual separate 124mm top cover file has local Z=0; original assembly uses Z48-50.
 lid_path=R/'mechanical/enclosure/SM128-L50-top-lid.step'
 lid=cq.importers.importStep(str(lid_path)).solids().vals()[0].translate(V(0,0,48))
 assert abs(bbox(lid)[2]-48)<1e-5 and abs(bbox(lid)[5]-50)<1e-5
 allitems={n:geom(a,n) for n,o in a.objects.items() if o.obj is not None and not n.startswith(('copper_independent_bridge_','VC_nominal_','P7_'))}
 powers={n:geom(p,n) for n in ('power_vertical_and_bends_only_1','power_vertical_and_bends_only_2','power_vertical_and_bends_only_3')}
 allitems.update(powers)
 drives=json.loads((R/'mechanical/geometry.json').read_text())['m2']
 frames=[];pcms=[];out=[];outline=face_top(vc[0]).outerWire()
 for lev,z in enumerate((32,38,44),1):
  print('bay',lev,'start',flush=True)
  # maximum planar footprint: exact 122mm G4 VC face, not square or guessed radius.
  panel=planar_solid(outline,z+.1,3.8)
  carrier=allitems[f'carrier_{lev}']
  # Source native PCB flattened contour is exported from the exact arcs and splines.
  # +0.51mm buffer includes a 0.01mm conservative chord discretization allowance.
  raw=json.loads((R/'storage/pcb/m2-btb30-native-geometry.json').read_text())['flattened_KiCad_contours']['outer']
  keep=[('carrier_outline_plus_0.51',Polygon(raw).simplify(.002,preserve_topology=True).buffer(CLEAR+.01,resolution=8))]
  # Conservative reserved 24x88 drives include entire socket+body service
  # envelope in the middle; actual drive/tail/screw are also checked below.
  for j,d in enumerate(drives,1):
   x,y=d['center'];keep.append((f'SSD{j}_24x88_plus_0.5',box(x-12-CLEAR,y-44-CLEAR,x+12+CLEAR,y+44+CLEAR)))
  # Every actual nominal solid in the 4mm bay, including partial power
  # FPC and three data FPCs, not just their centerlines. Use per-solid
  # projection bounds to avoid blocking a whole compound's empty region.
  for n,q in allitems.items():
   if n.startswith(('carrier_','L'+str(lev)+'_SSD')):continue
   for si,s in enumerate(q.Solids()):
    x0,y0,z0,x1,y1,z1=bbox(s)
    if z1<=z+.00001 or z0>=z+4-.00001:continue
    keep.append((n+'_'+str(si),box(x0-CLEAR,y0-CLEAR,x1+CLEAR,y1+CLEAR)))
  cut=unary_union([q for _,q in keep])
  polys=[cut] if cut.geom_type=='Polygon' else list(cut.geoms)
  cuts=[]
  def wire(coords):
   pts=[V(x,y,z-1) for x,y in coords];return cq.Wire.makePolygon(pts)
  for g in polys:
   cuts.append(cq.Solid.extrudeLinear(wire(g.exterior.coords),[wire(r.coords) for r in g.interiors],V(0,0,6)))
  print('bay',lev,'keepouts',len(keep),'unified cuts',len(cuts),flush=True)
  panel=panel.cut(*cuts).clean()
  print('bay',lev,'boolean done',flush=True)
  solids=sorted(panel.Solids(),key=lambda q:-q.Volume());assert solids and solids[0].isValid()
  # Any inaccessible isolated pockets do not get copper; only maximal
  # connected component of the fully allowed planar region is retained.
  frame=solids[0];assert len(frame.Solids())==1
  area=frame.Volume()/3.8
  # ensure flat bottom/top full area, export individual PCM nominal solids
  fw=face_top(frame).outerWire();face=face_top(frame)
  # actual shape copied in face, holes retained
  def film(zz):
   ff=face.translate(V(0,0,zz-face.Center().z))
   return cq.Solid.extrudeLinear(ff.outerWire(),ff.innerWires(),V(0,0,.1))
  lo,hi=film(z),film(z+3.9)
  assert abs(lo.Volume()/.1-area)<.001 and abs(hi.Volume()/.1-area)<.001
  frames.append(frame);pcms.append((lo,hi))
  print('bay',lev,'face contacts built',flush=True)
  # Tessellate the *actual* flat native face and verify area against analytic CAD.
  # The mesh union is a readback/projection check; native STEP is exact G4 exterior.
  vs,ts=face.tessellate(.025,.05)
  proj=unary_union([Polygon([(vs[k].x,vs[k].y) for k in tri]) for tri in ts])
  assert proj.is_valid and abs(proj.area-area)<1.0,(proj.area,area)
  assert proj.intersection(cut).area<.06,proj.intersection(cut).area
  # For every piece, its XY AABB lies at least 0.5mm from kept face,
  # independently proving no collision throughout the full bay thickness.
  # PCB uses its native sampled outline rather than its larger AABB.
  crit=[];actual=[]
  for n,q in allitems.items():
   if n.startswith('carrier_'):continue
   for si,s in enumerate(q.Solids()):
    x0,y0,z0,x1,y1,z1=bbox(s)
    if z1<=z+.00001 or z0>=z+4-.00001:continue
    d=proj.distance(box(x0,y0,x1,y1))
    assert d>=CLEAR-.015,(lev,n,d)
    crit.append((n,d));actual.append((n,d,s))
  # Check carrier outline separately and verify full 24x88 envelope clearance.
  assert proj.distance(Polygon(raw))>=CLEAR-.015
  for j,drive in enumerate(drives,1):
   x,y=drive['center'];d=proj.distance(box(x-12,y-44,x+12,y+44))
   assert d>=CLEAR-.015
   crit.append(('SSD%d_reserved_24x88'%j,d))
  # Exact CAD Boolean spot-check of nearest source solid; complete planar
  # geometric exclusion is above. Also check actual upper/lower VC/shell.
  for n,d,s in sorted(actual,key=lambda t:t[1])[:3]:
   assert overlap(frame,s)==0,(lev,n)
  print('bay',lev,'projected all-component and nearest exact clearance passed',flush=True)
  assert all(overlap(frame,q)==0 for q in vc+[shell,lid]+[lo,hi])
  assert all(overlap(lo,q)==0 and overlap(hi,q)==0 for q in vc+[shell,lid])
  assert abs(gap(frame,vc[lev-1])-.1)<1e-5
  upper=vc[lev] if lev<3 else lid
  assert abs(gap(frame,upper)-.1)<1e-5
  def ringcoords(w):return [[float(x),float(y)] for x,y in w.coords]
  polys=[proj] if proj.geom_type=='Polygon' else list(proj.geoms)
  (H/f'frame-{lev}-projection.json').write_text(json.dumps(dict(area_mm2=area,mesh_area_mm2=proj.area,polygons=[dict(outer=ringcoords(g.exterior),holes=[ringcoords(r) for r in g.interiors]) for g in polys]),separators=(',',':'))+'\n')
  cq.exporters.export(frame,str(H/f'copper-frame-bay-{lev}.step'))
  out.append(dict(layer=lev,z_span_mm=[z+.1,z+3.9],pcm_layer_mm=.1,actual_connected_area_mm2=mm(area),gross_allowable_area_including_discarded_islands_mm2=mm(panel.Volume()/3.8),discarded_islands=[mm(s.Volume()/3.8) for s in solids[1:]],mass_g=mm(frame.Volume()*.00896),min_clearance_mm=min(d for _,d in crit),nearest_projected_items=sorted(crit,key=lambda t:t[1])[:8],all_projected_parts_checked=len(actual),actual_nearest_exact_checks=3,mesh_area_mm2=mm(proj.area),shell_gap_mm=gap(frame,shell),lower_face_gap_mm=gap(frame,vc[lev-1]),upper_face_gap_mm=gap(frame,upper),no_overlap=True,keepout_count=len(keep)))
  print(out[-1],flush=True)
 # Name-coded native assembly, preserve source STEP objects exactly, add power envelopes.
 asm=cq.Assembly(name='SM128 unified maximum-area planar copper frames per bay')
 for n,o in a.objects.items():
  if o.obj is None or n.startswith('copper_independent_bridge_'):continue
  asm.add(geom(a,n),name=n,color=o.color)
 asm.add(lid,name='actual_124mm_top_lid_Z48_50',color=cq.Color(.67,.72,.76,.25))
 for n,q in powers.items():asm.add(q,name=n,color=cq.Color(.65,.28,.10))
 for i,q in enumerate(frames,1):
  asm.add(q,name=f'unified_copper_frame_bay_{i}',color=cq.Color(.84,.39,.13))
  for j,film in enumerate(pcms[i-1]):asm.add(film,name=f'PCM_bay_{i}_face_{j+1}',color=cq.Color(.80,.80,.76,.5))
  cq.exporters.export(q,str(H/f'copper-frame-bay-{i}.step'))
 path=H/'unified-copper-frames-full-stack.step';asm.save(str(path))
 reopened=cq.Assembly.importStep(str(path))
 for i,q in enumerate(frames,1):
  m=geom(reopened,f'unified_copper_frame_bay_{i}');assert len(m.Solids())==1 and m.isValid() and abs(m.Volume()-q.Volume())<.001
  assert abs(geom(reopened,f'PCM_bay_{i}_face_1').Volume()-pcms[i-1][0].Volume())<.001
 assert all(x.obj is None or x.obj.isValid() for x in reopened.objects.values())
 res=dict(source_sha256=dict(zip(NAMES,SHA)),top_lid_source_sha256=hashlib.sha256(lid_path.read_bytes()).hexdigest(),original_3_rail_mass_g=mm(sum(x.Volume() for x in old)*.00896),old_bay_section_mm2=1978.228858,new_frames=out,new_total_mass_g=mm(sum(q.Volume() for q in frames)*.00896),shape='largest connected available planar footprint constrained by conservative 0.5mm clearance and full bay projection',solid_count=len(reopened.toCompound().Solids()),assembly_clearances_nominal_only=True,temperature_model_qualified=False,pcm_compression_qualified=False)
 (H/'fit.json').write_text(json.dumps(res,indent=2)+'\n');print(res,flush=True)
if __name__=='__main__':main()
