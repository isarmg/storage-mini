#!/usr/bin/env python3
"""Actual 93-piece XBF + nominal new/moved package envelope check for unreleased A5."""
import cadquery as cq,pathlib,sys,json,hashlib
R=pathlib.Path(__file__).resolve().parent;D=R.parent;src=pathlib.Path(sys.argv[1]);sha=hashlib.sha256(src.read_bytes()).hexdigest()
a4=json.loads((D/'pp3-central-a4/mechanical-fit.json').read_text());prior=json.loads((D/'integrated-power-study/mechanical-fit.json').read_text());assert sha==a4['native_sha256']==prior['native_sha256'] and not a4['native_collisions'] and not a4['other_board_collisions']
A=cq.Assembly.load(str(src),'XBF');old={n:o.obj.moved(o.loc)for n,o in A.objects.items()if o.obj is not None}
def box(v):return cq.Workplane().box(v[3]-v[0],v[4]-v[1],v[5]-v[2],centered=False).translate(v[:3]).val()
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
P=json.loads((R/'parts.json').read_text());q=json.loads((D/'pp3-central-a4/parts.json').read_text());orig={a['ref']:a for a in q}
baseline={};new={}
for a in P:
 if a['ref'] in orig:
  b=orig[a['ref']];assert all(a[k]==b[k] for k in ('angle','w','d','h','footprint','pins','value'))
  if not a.get('gate_a5_moved_from'):
   assert (a['gx'],a['gy'])==(b['gx'],b['gy']);baseline[a['ref']]=True;continue
  assert a['gate_a5_moved_from']==[b['gx'],b['gy']]
 if not a['h']:continue
 w,d,h=a['w'],a['d'],a['h'];w,d=(d,w)if a['angle']%180 else(w,d);x,y=a['gx'],a['gy'];new[a['ref']]=[x-w/2,y-d/2,13.6,x+w/2,y+d/2,13.6+h]
v=[min(z[i] for z in new.values())for i in range(3)]+[max(z[i]for z in new.values())for i in range(3,6)]
def check(g):
 return ({k:round(v,6)for k,q in old.items()if(v:=overlap(g,q))>.001},{k:round(v,6)for k,q in prior['retained_board_boxes'].items()if(v:=overlap(g,box(q)))>.001})
h,hh=check(box(v)); print('broad',h,hh,flush=True);hits={};b_hits={}
if h or hh:
 for k,v1 in new.items():
  h1,hh1=check(box(v1))
  if h1:hits[k]=h1
  if hh1:b_hits[k]=hh1
d={'native_sha256':sha,'native_parts':len(old),'unchanged_inherited_body_count':len(baseline),'new_or_moved_nonzero_body_count':len(new),'body_boxes':new,'broad_box':v,'broad_native_hits':h,'broad_other_board_hits':hh,'native_collisions':hits,'other_board_collisions':b_hits,'note':'Actual XBF nominal package box intersections only, not package vendor STEP, wire routing, creepage, thermal or tolerance proof.'}
(R/'mechanical-fit.json').write_text(json.dumps(d,indent=2)+'\n');assert not hits and not b_hits;print(len(new),len(old),flush=True)
