"""Actual native dock fit for two moved body envelopes; J119 plug insertion uncertain."""
import cadquery as cq,pathlib,sys,json,hashlib
R=pathlib.Path(__file__).resolve().parent; D=R.parent
src=pathlib.Path(sys.argv[1]);sha=hashlib.sha256(src.read_bytes()).hexdigest()
prior=json.loads((D/'integrated-power-study/mechanical-fit.json').read_text())
parent=json.loads((D/'pp3-gate-a5/mechanical-fit.json').read_text())
assert sha==prior['native_sha256']==parent['native_sha256'] and not parent['native_collisions'] and not parent['other_board_collisions']
A=cq.Assembly.load(str(src),'XBF');native={n:o.obj.moved(o.loc)for n,o in A.objects.items()if o.obj is not None}
def box(v):return cq.Workplane().box(v[3]-v[0],v[4]-v[1],v[5]-v[2],centered=False).translate(v[:3]).val()
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
def bodies(path):
 out={}
 for a in json.loads(path.read_text()):
  if not a['h']:continue
  w,d,h=a['w'],a['d'],a['h'];w,d=(d,w)if a['angle']%180 else(w,d);x,y=a['gx'],a['gy'];out[a['ref']]=[x-w/2,y-d/2,13.6,x+w/2,y+d/2,13.6+h]
 return out
old=bodies(D/'pp3-gate-a5/parts.json');new=bodies(R/'parts.json');assert {k for k in new if new[k]!=old[k]}=={'U101','J119'}
def hits(v):
 g=box(v);return ({k:round(w,6)for k,q in native.items() if (w:=overlap(g,q))>.001},{k:round(w,6)for k,q in prior['retained_board_boxes'].items()if(w:=overlap(g,box(q)))>.001})
for k in ('U101','J119'):assert not any(hits(new[k])),(k,hits(new[k]))
def plug(b):
 j=b['J119'];x=(j[0]+j[3])/2; y=j[1]
 # Conservative full outside plug envelope before engagement, no implied actual z or stroke.
 return [x-2.5,y-5.7,13.6,x+2.5,y,13.6+4.15]
def find(v,b):return {k:round(w,6)for k,q in b.items() if k!='J119' and (w:=overlap(box(v),box(q)))>.001}
ob,nb=plug(old),plug(new);oh,nh=find(ob,old),find(nb,new)
# Moved body and full hypothetical plug envelope shift equally in y; MCU overlap must not increase.
assert nh.get('U101',0)<=oh.get('U101',0)+1e-6,(oh,nh)
d=dict(native_sha256=sha,native_parts=len(native),moved_body_boxes={k:new[k] for k in ('U101','J119')},moved_body_native_collisions={},moved_body_other_board_collisions={},plug_envelope_old=ob,plug_envelope_new=nb,plug_body_conservative_hits_old=oh,plug_body_conservative_hits_new=nh,plug_native_and_other_boards_old=hits(ob),plug_native_and_other_boards_new=hits(nb),note='GHR-03V-S actual 5.00x5.70x4.15mm body envelope conservatively wholly outside side header at board surface; engagement depth, z, stroke, hand access and cable bend unresolved. Nominal component-body fit only; not production fit.')
(R/'mechanical-fit.json').write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
print(json.dumps(d,indent=2))
