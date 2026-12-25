"""Actual native dock and nominal conservative GHR-04V-S plug envelope for three unchanged headers."""
import cadquery as cq,pathlib,sys,json,hashlib
R=pathlib.Path(__file__).resolve().parent;D=R.parent;src=pathlib.Path(sys.argv[1])
sha=hashlib.sha256(src.read_bytes()).hexdigest();prior=json.loads((D/'integrated-power-study/mechanical-fit.json').read_text());old=json.loads((D/'control-buttons-a9/mechanical-fit.json').read_text())
assert sha==prior['native_sha256']==old['native_sha256']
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
  w,d,h=a['w'],a['d'],a['h'];w,d=(d,w)if a['angle']%180 else(w,d);x,y=a['gx'],a['gy'];z0,z1=(12-h-.1,12)if a.get('side')=='B'else(13.6,13.6+h)
  out[a['ref']]=[x-w/2,y-d/2,z0,x+w/2,y+d/2,z1]
 return out
body=bodies(R/'parts.json');assert body==bodies(D/'control-buttons-a9/parts.json')
plugs={}
for r in ('J109','J110','J111'):
 j=body[r];x=(j[0]+j[3])/2;y=(j[1]+j[4])/2
 if r=='J111':v=[j[3],y-3.125,13.6,j[3]+5.7,y+3.125,17.75]
 else:v=[x-3.125,j[1]-5.7,13.6,x+3.125,j[1],17.75]
 g=box(v)
 def hits(shapes):return {k:round(w,6)for k,q in shapes.items()if(w:=overlap(g,q))>.001}
 plugs[r]=dict(conservative_envelope=v,native_intersections=hits(native),other_board_intersections=hits({k:box(q)for k,q in prior['retained_board_boxes'].items()}),same_board_body_intersections=hits({k:box(q)for k,q in body.items()if k!=r}))
d=dict(native_sha256=sha,native_parts=len(native),all_component_body_envelopes_unchanged=True,plugs=plugs,mating_housing='GHR-04V-S nominal 6.25x5.7x4.15mm',contact='SSHL-002T-P0.2 AWG30-26 insulated OD 0.76-1.0mm',prior_reset_nominal_floor_gap_mm=old['nearest_actual_downward_BRep_ray_hit_mm'][0],note='Hypothetical pre-engagement full external housing volume at PCB-level, actual insertion stroke, wire bend, connector tolerances, thermal sensor endpoint and contact pressure not validated; no new PCB/component-body placement.')
(R/'mechanical-fit.json').write_text(json.dumps(d,indent=2,sort_keys=True)+'\n');print(json.dumps(d,indent=2),flush=True)
