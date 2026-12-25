"""Native XBF fit for four existing shifted components and new backside capacitor."""
import cadquery as cq,pathlib,sys,json,hashlib
R=pathlib.Path(__file__).resolve().parent;D=R.parent;src=pathlib.Path(sys.argv[1])
sha=hashlib.sha256(src.read_bytes()).hexdigest();old=json.loads((D/'control-swd-a8/mechanical-fit.json').read_text());prior=json.loads((D/'integrated-power-study/mechanical-fit.json').read_text())
assert sha==old['native_sha256']==prior['native_sha256']
A=cq.Assembly.load(str(src),'XBF');native={n:o.obj.moved(o.loc)for n,o in A.objects.items()if o.obj is not None}
def box(v):return cq.Workplane().box(v[3]-v[0],v[4]-v[1],v[5]-v[2],centered=False).translate(v[:3]).val()
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
P=json.loads((R/'parts.json').read_text());oldp={a['ref']:a for a in json.loads((D/'control-swd-a8/parts.json').read_text())}
moves={'R113','R114','C104','C105','C601'};shape={}
for a in P:
 if a['ref'] not in moves:continue
 w,d,h=a['w'],a['d'],a['h'];w,d=(d,w)if a['angle']%180 else(w,d);x=a['gx'];y=a['gy']
 if a['ref']=='C601':z0=12-h-.1;z1=12 # nominal 0.1mm explicit assembly allowance
 else:z0=13.6;z1=13.6+h
 shape[a['ref']]=[x-w/2,y-d/2,z0,x+w/2,y+d/2,z1]
assert set(shape)==moves
out={};h1={};h2={}
for r,v in shape.items():
 g=box(v);q={k:round(w,6)for k,o in native.items()if(w:=overlap(g,o))>.001};q2={k:round(w,6)for k,o in prior['retained_board_boxes'].items()if(w:=overlap(g,box(o)))>.001}
 if q:h1[r]=q
 if q2:h2[r]=q2
# Actual downward BRep ray at center/corners over reset body. Full shell is not excluded by its global bbox.
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Pnt,gp_Dir,gp_Lin
v=shape['C601']; probes=[]
for k,o in native.items():
 b=o.BoundingBox()
 if b.xmax<=v[0] or b.xmin>=v[3] or b.ymax<=v[1]or b.ymin>=v[4] or b.zmin>=v[2]:continue
 intr=IntCurvesFace_ShapeIntersector();intr.Load(o.wrapped,1e-7)
 for x in [v[0]+.001,(v[0]+v[3])/2,v[3]-.001]:
  for y in [v[1]+.001,(v[1]+v[4])/2,v[4]-.001]:
   intr.Perform(gp_Lin(gp_Pnt(x,y,v[2]),gp_Dir(0,0,-1)),0,5)
   for j in range(1,intr.NbPnt()+1): 
    if intr.WParameter(j)>=0:probes.append((round(intr.WParameter(j),6),k,round(x,5),round(y,5)))
d=dict(native_sha256=sha,native_parts=len(native),moved_or_new_bodies=shape,native_collisions=h1,other_board_collisions=h2,reset_body_plus_solder_nominal_height_mm=.65,nearest_actual_downward_BRep_ray_hit_mm=sorted(probes)[0]if probes else None,downward_ray_hits=sorted(probes),j119_existing_unreleased=old['plug_body_conservative_hits_new'],note='Actual nominal bodies including C601 backside 0.1mm solder allowance; no assembly tolerance or harness qualification. Prior J119 conservative plug conflict remains.')
(R/'mechanical-fit.json').write_text(json.dumps(d,indent=2,sort_keys=True)+'\n');print(d,flush=True);assert not h1 and not h2
