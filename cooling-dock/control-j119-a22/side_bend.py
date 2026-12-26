"""Independent actual XBF bend screen for the non-adopted lower/outward GH candidate."""
import cadquery as cq,pathlib,json,sys,hashlib
R=pathlib.Path(__file__).resolve().parent;D=R.parent;src=pathlib.Path(sys.argv[1])
sha=hashlib.sha256(src.read_bytes()).hexdigest();p=json.loads((D/'integrated-power-study/mechanical-fit.json').read_text());assert sha==p['native_sha256']
A=cq.Assembly.load(str(src),'XBF');native={n:o.obj.moved(o.loc)for n,o in A.objects.items()if o.obj is not None};assert len(native)==93
def box(v):return cq.Workplane().box(v[3]-v[0],v[4]-v[1],v[5]-v[2],centered=False).translate(v[:3]).val()
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
same={}
for a in json.loads((D/'control-j111-a21/parts.json').read_text()):
 if not a['h']or a['ref']=='J119':continue
 w,d,h=a['w'],a['d'],a['h'];w,d=(d,w)if a['angle']%180 else(w,d);x,y=a['gx'],a['gy'];z0,z1=(12-h-.1,12)if a.get('side')=='B'else(13.6,13.6+h)
 same[a['ref']]=box([x-w/2,y-d/2,z0,x+w/2,y+d/2,z1])
other={k:box(v)for k,v in p['retained_board_boxes'].items()}
def hits(q,shapes):return {k:round(v,6)for k,s in shapes.items()if(v:=overlap(q,s))>.001}
res={}
# Existing-boundary sensitivity x10.75,y56.5, angle0, GH horizontal; no adoption.
# True unseated fully external housing ends at global y144.65. R5 + 5 mm straight.
for ny,stage in [(142.25,'mated_approximate'),(144.65,'unseated_full')]:
 for sign in (-1,1):
  x,y,z=45.75,ny,15.675;r=5
  p0=cq.Vector(x,y,z);pm=cq.Vector(x+sign*r*(1-2**-.5),y+r*2**-.5,z)
  p1=cq.Vector(x+sign*r,y+r,z);p2=cq.Vector(x+sign*(r+5),y+r,z)
  path=cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(p0,pm,p1),cq.Edge.makeLine(p1,p2)])
  q=cq.Workplane('XZ',origin=(x,y,z)).rect(3.75,1.1).sweep(path,isFrenet=True).val();assert q.isValid()
  k=stage+str(sign);res[k]={'volume_mm3':round(q.Volume(),6),'native':hits(q,native),'other':hits(q,other),'same':hits(q,same)};print(k,res[k],flush=True)
(R/'side-bend.json').write_text(json.dumps(dict(native_sha=sha,solids=len(native),nonadopted_position=[10.75,56.5,0],sensitivity_only=True,results=res),sort_keys=True,indent=2)+'\n')
