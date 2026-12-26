"""A22 non-adopted sensitivity representatives; actual 93 XBF solids, not a qualification."""
import cadquery as cq,pathlib,json,sys,hashlib,math
R=pathlib.Path(__file__).resolve().parent;D=R.parent;src=pathlib.Path(sys.argv[1])
sha=hashlib.sha256(src.read_bytes()).hexdigest();prior=json.loads((D/'integrated-power-study/mechanical-fit.json').read_text());assert sha==prior['native_sha256']
P=json.loads((D/'control-j111-a21/parts.json').read_text());A=cq.Assembly.load(str(src),'XBF')
native={n:o.obj.moved(o.loc)for n,o in A.objects.items()if o.obj is not None};assert len(native)==93 and all(x.isValid()for x in native.values())
def box(v):return cq.Workplane().box(v[3]-v[0],v[4]-v[1],v[5]-v[2],centered=False).translate(v[:3]).val()
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
same={}
for a in P:
 if not a['h']or a['ref']=='J119':continue
 w,d,h=a['w'],a['d'],a['h'];w,d=(d,w)if a['angle']%180 else(w,d);x,y=a['gx'],a['gy'];z0,z1=(12-h-.1,12)if a.get('side')=='B'else(13.6,13.6+h)
 same[a['ref']]=box([x-w/2,y-d/2,z0,x+w/2,y+d/2,z1])
other={k:box(v)for k,v in prior['retained_board_boxes'].items()}
def hits(q,shapes):return {k:round(v,6)for k,s in shapes.items()if(v:=overlap(q,s))>.001}
def report(q):return dict(native=hits(q,native),same_board=hits(q,same),other_board=hits(q,other))
def rect(x,y,a,local,z0,z1):
 u,v,w,t=local
 pts=[(x+s*(1 if a==0 else -1),y+r*(1 if a==0 else -1))for s in (u,w)for r in (v,t)]
 return [min(s for s,r in pts),min(r for s,r in pts),z0,max(s for s,r in pts),max(r for s,r in pts),z1]
def ribbon(x,y,z,sign):
 rad=5;p0=cq.Vector(x,y,z);pm=cq.Vector(x,y+sign*rad*(1-2**-.5),z+rad*2**-.5);p1=cq.Vector(x,y+sign*rad,z+rad);p2=cq.Vector(x,y+sign*(rad+5),z+rad)
 path=cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(p0,pm,p1),cq.Edge.makeLine(p1,p2)])
 q=cq.Workplane('XY',origin=(x,y,z)).rect(3.75,1.1).sweep(path,isFrenet=True).val();assert q.isValid()
 return q
# Each representative chosen from actual existing-boundary sensitivity results by region/type.
cases=[('old','Horizontal',31,37.75,180),('local_side','Horizontal',32,37.5,180),('lower_side_out','Horizontal',10.75,56.5,0),('lower_side_in','Horizontal',10.75,56.5,180),('local_top','Vertical',32,37.5,0),('lower_top_0','Vertical',10.75,56.25,0),('lower_top_180','Vertical',10.75,56.25,180)]
res={}
for label,typ,px,py,a in cases:
 x,y=px+35,py+80;r={}
 if typ=='Horizontal':
  # GH SM03 F.Fab mouth +2.45; no collision shortcut using old approximate body.
  limits={'head':rect(x,y,a,(-3.5,-1.6,3.5,2.45),13.6,17.85),'unseated':rect(x,y,a,(-2.5,2.45,2.5,8.15),13.6,17.75),'axial':rect(x,y,a,(-2.75,8.15,2.75,13.15),13.6,17.75)}
 else:
  # GH BM03 exact F.Fab body, GHR03 full 5 x4.15 x5.7 unseated. 7.3mm total mated.
  limits={'head':rect(x,y,a,(-3.5,-2.5,3.5,1.75),13.6,17.65),'seated':rect(x,y,a,(-2.5,-2.45,2.5,1.7),17.65,20.9),'unseated':rect(x,y,a,(-2.5,-2.45,2.5,1.7),17.65,23.35),'axial':rect(x,y,a,(-2.75,-2.7,2.75,1.95),23.35,28.35)}
 for k,v in limits.items():
  r[k]=dict(bbox=v,hits=report(box(v)));print(label,k,r[k],flush=True)
 if typ=='Vertical':
  for stage,z in [('seated',20.9),('unseated',23.35)]:
   for sign in (-1,1):
    q=ribbon(x,y+(-.375 if a==0 else .375),z,sign);k=stage+'_bend_'+str(sign);r[k]=dict(volume_mm3=round(q.Volume(),6),hits=report(q));print(label,k,r[k],flush=True)
 res[label]=dict(position_pcb=[px,py,a],type=typ,results=r)
(R/'nominal-fit.json').write_text(json.dumps(dict(native_sha=sha,native_valid_solids=len(native),cases=res,not_adopted=True,sensitivity_only=True),sort_keys=True,indent=2)+'\n')
