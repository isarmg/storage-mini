"""Nominal real XBF readback fit of the only two moved component-body envelopes."""
import cadquery as cq,pathlib,sys,json,hashlib,math
R=pathlib.Path(__file__).resolve().parent;D=R.parent;src=pathlib.Path(sys.argv[1]);sha=hashlib.sha256(src.read_bytes()).hexdigest()
prior=json.loads((D/'integrated-power-study/mechanical-fit.json').read_text());old=json.loads((D/'control-fan-a13/mechanical-fit.json').read_text());assert sha==prior['native_sha256']==old['native_sha256']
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
oldbody=bodies(D/'control-fan-a13/parts.json');body=bodies(R/'parts.json');changed={k for k in body if body[k]!=oldbody[k]};assert changed=={'U104','C106'}
other={k:box(q)for k,q in prior['retained_board_boxes'].items()}
def hits(g,shapes):return {k:round(w,6)for k,q in shapes.items()if(w:=overlap(g,q))>.001}
def gap(a,b):return math.hypot(*[max(a[i]-b[i+3],b[i]-a[i+3],0)for i in range(2)])
def moved_report(d,r):
 g=box(d[r]);other_body={k:box(v)for k,v in d.items()if k!=r}
 near=sorted((gap(d[r],v),k)for k,v in d.items()if k!=r and not(d[r][2]>=v[5]or d[r][5]<=v[2]))
 return dict(envelope=d[r],native_hits=hits(g,native),other_board_hits=hits(g,other),same_board_hits=hits(g,other_body),nearest_same_side_bbox_gap_mm=near[:3])
j=body['J118'];x=(j[0]+j[3])/2;plug=[x-5,j[4],13.6,x+5,j[4]+5.7,17.75];g=box(plug)
old_hits=hits(g,{k:box(q)for k,q in oldbody.items()if k!='J118'});new_hits=hits(g,{k:box(q)for k,q in body.items()if k!='J118'})
assert all(v<=old_hits.get(k,0)+1e-6 for k,v in new_hits.items()),(old_hits,new_hits)
report=dict(native_sha256=sha,native_parts=len(native),moved={k:{'old':moved_report(oldbody,k),'new':moved_report(body,k)}for k in sorted(changed)},unchanged_other_component_envelopes=len(body)-len(changed),J118=dict(mating_housing='GHR-07V-S nominal10x5.7x4.15mm',conservative_envelope=plug,native_hits=hits(g,native),other_board_hits=hits(g,other),old_same_board_hits=old_hits,new_same_board_hits=new_hits),prior_fan_housing_envelopes_unchanged=True,note='Nominal conservative full external housing sweep, not actual insertion stroke, tolerances or wire bend. J118 remains unqualified. No actuation or manufacture.')
assert all(not d['new']['native_hits'] and not d['new']['other_board_hits']and not d['new']['same_board_hits']for d in report['moved'].values()),report
(R/'mechanical-fit.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,indent=2))
