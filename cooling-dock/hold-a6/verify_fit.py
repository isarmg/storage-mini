#!/usr/bin/python3
"""Actual 93-part native XBF; new/replaced body envelopes plus unchanged prior four-board study."""
import cadquery as cq,pathlib,sys,json,hashlib
R=pathlib.Path(__file__).resolve().parent;D=R.parent;src=pathlib.Path(sys.argv[1]);sha=hashlib.sha256(src.read_bytes()).hexdigest()
prior=json.loads((D/'integrated-power-study/mechanical-fit.json').read_text());assert sha==prior['native_sha256']
A=cq.Assembly.load(str(src),'XBF');old={n:o.obj.moved(o.loc) for n,o in A.objects.items() if o.obj is not None}
def box(v):return cq.Workplane().box(v[3]-v[0],v[4]-v[1],v[5]-v[2],centered=False).translate(v[:3]).val()
def volume(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
parts=json.loads((R/'parts.json').read_text());new={}
for r in parts:
 if r['source_group']!='HOLD_A6' and not r.get('hold_a6_moved_from'):continue
 if not r['h']:continue
 w,d,h=r['w'],r['d'],r['h'];w,d=(d,w)if r['angle']%180 else (w,d);x,y=r['gx'],r['gy']
 new[r['ref']]=[x-w/2,y-d/2,13.6,x+w/2,y+d/2,13.6+h]
assert len(new)==12
native_hits={};board_hits={}
for k,b in new.items():
 g=box(b);h={n:round(v,6)for n,q in old.items()if(v:=volume(g,q))>.001};hh={n:round(v,6)for n,q in prior['retained_board_boxes'].items()if(v:=volume(g,box(q)))>.001}
 print(k,h,hh,flush=True)
 if h:native_hits[k]=h
 if hh:board_hits[k]=hh
d={'native_sha256':sha,'native_parts':len(old),'new_or_replaced_bodies':new,'native_collisions':native_hits,'other_board_collisions':board_hits,'note':'Nominal XBF geometry, conservative rectangular lead/body envelopes; no lead route, tolerance, vent, thermal, insulation or assembly qualification.'}
(R/'mechanical-fit.json').write_text(json.dumps(d,indent=2)+'\n');assert not native_hits and not board_hits
