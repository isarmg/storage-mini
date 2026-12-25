"""Nominal three-wire top-entry cable bend research on actual native solids."""
import cadquery as cq,pathlib,json,sys,hashlib,math
R=pathlib.Path(__file__).resolve().parent;D=R.parent;src=pathlib.Path(sys.argv[1])
sha=hashlib.sha256(src.read_bytes()).hexdigest();old=json.loads((D/'integrated-power-study/mechanical-fit.json').read_text());assert sha==old['native_sha256']
A=cq.Assembly.load(str(src),'XBF');native={n:o.obj.moved(o.loc)for n,o in A.objects.items()if o.obj is not None};print('native read',len(native),flush=True)
# Actual nominal conductor diameter0.76–1.0mm per JST, use0.55mm radius (0.1mm diam margin).
# R5 is design screen only, not vendor-qualified cable bend. Tube starts at top of whole mated or fully unseated housing.
def tube(x,y,z,sign,r=5):
 p0=cq.Vector(x,y,z);pm=cq.Vector(x,y+sign*r*(1-2**-.5),z+r*2**-.5);p1=cq.Vector(x,y+sign*r,z+r);p2=cq.Vector(x,y+sign*(r+5),z+r)
 path=cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(p0,pm,p1),cq.Edge.makeLine(p1,p2)])
 q=cq.Workplane('XY',origin=(x,y,z)).rect(9,1.1).sweep(path,isFrenet=True).val();assert q.isValid()and q.Volume()>0
 return q
def box(v):return cq.Workplane().box(v[3]-v[0],v[4]-v[1],v[5]-v[2],centered=False).translate(v[:3]).val()
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0.
 return a.intersect(b).Volume()
P=json.loads((D/'control-watchdog-a14/parts.json').read_text())
def bodies():
 out={}
 for a in P:
  if not a['h']or a['ref']=='J118':continue
  w,d,h=a['w'],a['d'],a['h'];w,d=(d,w)if a['angle']%180 else(w,d);x,y=a['gx'],a['gy'];z0,z1=(12-h-.1,12)if a.get('side')=='B'else(13.6,13.6+h)
  out[a['ref']]=box([x-w/2,y-d/2,z0,x+w/2,y+d/2,z1])
 return out
other={k:box(v)for k,v in old['retained_board_boxes'].items()};same=bodies()
def hits(q,shapes):return {k:round(v,6)for k,s in shapes.items()if(v:=overlap(q,s))>.001}
res={}
for z,stage in [(20.9,'fully_mated'),(23.35,'unseated_full_housing')]:
 for sign in (-1,):
  k=stage+('_minus_Y'if sign<0 else '_plus_Y');print('checking',k,flush=True)
  # plug geometric centre is shifted -.375mm from footprint, x positions 1.25mm apart.
  qs=[tube(79,102.375,z,sign)]
  res[k]={'native_hits':[hits(q,native)for q in qs],'other_board_hits':[hits(q,other)for q in qs],'same_board_hits':[hits(q,same)for q in qs],'tube_each_volume_mm3':[round(q.Volume(),6)for q in qs]}
  print(res[k],flush=True)
result=dict(native_sha256=sha,native_solids=len(native),hypothetical_ribbon_width_mm=9,hypothetical_ribbon_thickness_mm=1.1,centerline_bend_radius_mm=5,after_bend_straight_mm=5,x_wire_centres_global=[79],wire_exit_y_global=102.375,wire_exit_positions_nominal_not_vendor_confirmed=True,options=res)
(R/'j118-ribbon-fit.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,indent=2))
