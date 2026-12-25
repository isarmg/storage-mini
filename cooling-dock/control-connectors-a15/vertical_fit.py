"""Nominal JST catalogue dimension boxes against actual native XBF. No connector STEP claimed."""
import cadquery as cq, pathlib,json,hashlib,sys,math
R=pathlib.Path(__file__).resolve().parent;D=R.parent;src=pathlib.Path(sys.argv[1]);sha=hashlib.sha256(src.read_bytes()).hexdigest()
P=json.loads((D/'control-watchdog-a14/parts.json').read_text());part={a['ref']:a for a in P};prior=json.loads((D/'integrated-power-study/mechanical-fit.json').read_text());assert sha==prior['native_sha256']
A=cq.Assembly.load(str(src),'XBF');native={n:o.obj.moved(o.loc)for n,o in A.objects.items()if o.obj is not None}
def box(v):return cq.Workplane().box(v[3]-v[0],v[4]-v[1],v[5]-v[2],centered=False).translate(v[:3]).val()
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0.
 return a.intersect(b).Volume()
def hits(g,shapes):return {k:round(w,6)for k,q in shapes.items()if(w:=overlap(g,q))>.001}
def bodies():
 out={}
 for a in P:
  if not a['h']:continue
  w,d,h=a['w'],a['d'],a['h'];w,d=(d,w)if a['angle']%180 else(w,d);x,y=a['gx'],a['gy'];z0,z1=(12-h-.1,12)if a.get('side')=='B'else(13.6,13.6+h)
  out[a['ref']]=[x-w/2,y-d/2,z0,x+w/2,y+d/2,z1]
 return out
def rot(x,y,ang):return [(x,y),(y,-x),(-x,-y),(-y,x)][(ang//90)%4]
def vrect(r,x,y,ang,z0,z1):
 p=[rot(i,j,ang)for i,j in((r[0],r[1]),(r[0],r[3]),(r[2],r[1]),(r[2],r[3]))]
 return [x+min(i for i,j in p),y+min(j for i,j in p),z0,x+max(i for i,j in p),y+max(j for i,j in p),z1]
def ray_z(shapes,x,y,z0=13.6):
 # Shape intersect vertical thin solid witness (not mathematical ray); report lowest actual hit.
 q=box([x-.025,y-.025,z0,x+.025,y+.025,99])
 out=[]
 for k,v in shapes.items():
  bb=v.BoundingBox()
  if not(bb.xmin<=x+.025 and bb.xmax>=x-.025 and bb.ymin<=y+.025 and bb.ymax>=y-.025 and bb.zmax>=z0):continue
  v2=v.intersect(q)
  if v2.Volume()>1e-5:out.append((round(v2.BoundingBox().zmin,6),k))
 return sorted(out)
bd=bodies();other={k:box(q)for k,q in prior['retained_board_boxes'].items()};report={}
for ref,ang in [('J118',180),('J119',0)]:
 a=part[ref];x,y=a['gx'],a['gy'];w=12 if ref=='J118'else 7;pw=10 if ref=='J118'else 5
 top=(-w/2,-2.5,w/2,1.75);plug=(-pw/2,-2.45,pw/2,1.7)
 # body actual nominal header4.05, fully seated7.3 per catalog. Extra full housing outside header plus5mm axial initial straight cable clearance.
 b=vrect(top,x,y,ang,13.6,17.65);seat=vrect(plug,x,y,ang,17.65,20.9);sweep=vrect(plug,x,y,ang,17.65,23.35)
 wire=vrect((plug[0]-.25,plug[1]-.25,plug[2]+.25,plug[3]+.25),x,y,ang,23.35,28.35)
 oldj=bd[ref];z0=13.6;z1=17.75
 oldp=[x-pw/2,oldj[4],z0,x+pw/2,oldj[4]+5.7,z1]if ref=='J118'else[x-pw/2,oldj[1]-5.7,z0,x+pw/2,oldj[1],z1]
 same={k:box(q)for k,q in bd.items()if k!=ref}
 vals={}
 for label,v in [('old_side_plug',oldp),('top_header_body',b),('top_seated_exposed_housing',seat),('top_full_unseated_housing',sweep),('top_initial_axial_wire_corridor',wire)]:
  g=box(v);vals[label]=dict(envelope=v,native_hits=hits(g,native),other_board_hits=hits(g,other),same_board_hits=hits(g,same))
 coords=[(wire[0]+.1,wire[1]+.1),(wire[0]+.1,wire[4]-.1),(wire[3]-.1,wire[1]+.1),(wire[3]-.1,wire[4]-.1),(x,y)]
 vals['native_upward_thin_ray_witnesses']=[(xx,yy,ray_z(native,xx,yy))for xx,yy in coords]
 report[ref]=vals
res=dict(native_sha256=sha,native_solids=len(native),connectors=report,source='JST eGH pp2-3 actual nominal dimensions; vendor STEP fetch returned403; no production stroke, bend radius/tolerance or human access proof')
(R/'vertical-fit.json').write_text(json.dumps(res,sort_keys=True,indent=2)+'\n');print(json.dumps(res,indent=2),flush=True)
