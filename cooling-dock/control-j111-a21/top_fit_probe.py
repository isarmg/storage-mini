"""Actual XBF nominal JST top-entry alignment screen, no changes written to A20."""
import cadquery as cq,pathlib,sys,json,hashlib,math
R=pathlib.Path(__file__).resolve().parent;D=R.parent;src=pathlib.Path(sys.argv[1]);sha=hashlib.sha256(src.read_bytes()).hexdigest()
prior=json.loads((D/'integrated-power-study/mechanical-fit.json').read_text());assert sha==prior['native_sha256']
P=json.loads((D/'control-fanout-a20/parts.json').read_text())
A=cq.Assembly.load(str(src),'XBF');native={n:o.obj.moved(o.loc)for n,o in A.objects.items()if o.obj is not None};assert len(native)==93;print('native read',len(native),flush=True)
def box(v):return cq.Workplane().box(v[3]-v[0],v[4]-v[1],v[5]-v[2],centered=False).translate(v[:3]).val()
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
def hits(g,shapes):return {k:round(v,6)for k,q in shapes.items()if(v:=overlap(g,q))>.001}
same={}
for a in P:
 if not a['h']or a['ref']=='J111':continue
 w,d,h=a['w'],a['d'],a['h'];w,d=(d,w)if a['angle']%180 else(w,d);x,y=a['gx'],a['gy'];z0,z1=(12-h-.1,12)if a.get('side')=='B'else(13.6,13.6+h)
 same[a['ref']]=box([x-w/2,y-d/2,z0,x+w/2,y+d/2,z1])
other={k:box(q)for k,q in prior['retained_board_boxes'].items()}
def report(g):return dict(native=hits(g,native),other_boards=hits(g,other),same_board=hits(g,same))
def rect(local,x,y,z0,z1):
 a,b,c,d=local;return [x+b,y-c,z0,x+d,y-a,z1]
# BM04 8.25mm nominal header width; JST GHR-04 6.25mm, 4.25 header depth, 4.15 housing depth, height4.05/7.3 mated.
x,y=91.2,98.
head=rect((-4.125,-2.5,4.125,1.75),x,y,13.6,17.65)
seat=rect((-3.125,-2.45,3.125,1.7),x,y,17.65,20.9)
unseat=rect((-3.125,-2.45,3.125,1.7),x,y,17.65,23.35)
axial=rect((-3.375,-2.7,3.375,1.95),x,y,23.35,28.35)
combined=[min(v[0]for v in(head,seat,unseat,axial)),min(v[1]for v in(head,seat,unseat,axial)),13.6,max(v[3]for v in(head,seat,unseat,axial)),max(v[4]for v in(head,seat,unseat,axial)),28.35]
r={}
for k,v in [('header',head),('seated',seat),('unseated',unseat),('axial',axial),('combined',combined)]:
 r[k]={'bbox':v,'hits':report(box(v))};print(k,r[k],flush=True)
# Half-width 2.625mm covers 4 wires pitch1.25mm OD1.0 each plus 0.125 margins.
def ribbon(x,y,z,sign):
 rad=5.;p0=cq.Vector(x,y,z);pm=cq.Vector(x+sign*rad*(1-2**-.5),y,z+rad*2**-.5);p1=cq.Vector(x+sign*rad,y,z+rad);p2=cq.Vector(x+sign*(rad+5),y,z+rad)
 path=cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(p0,pm,p1),cq.Edge.makeLine(p1,p2)])
 q=cq.Workplane('XY',origin=(x,y,z)).rect(1.1,5.25).sweep(path,isFrenet=True).val();assert q.isValid()
 return q
for zz,label in [(20.9,'seated'),(23.35,'unseated')]:
 for sign in (-1,1):
  k=label+'_bend_'+('minus_X'if sign<0 else'plus_X');q=ribbon(x-.375,y,zz,sign);r[k]={'volume_mm3':round(q.Volume(),6),'hits':report(q)};print(k,r[k],flush=True)
out=dict(native_sha256=sha,native_parts=len(native),J111_new_centre_pcb=[56.2,18.0],new_centre_global=[x,y],orientation_deg=90,model='BM04B-GHS-TBT/GHR-04V-S nominal catalogue envelopes; no supplier STEP; 5mm radius assumed nonqualified',results=r)
(R/'top-fit-probe.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
