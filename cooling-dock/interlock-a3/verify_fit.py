#!/usr/bin/env python3
"""Nominal actual XBF intersection, inherited board envelope containment, and direct-wire pad placement.
No wiring, isolation, thermal, mounting, or production qualification."""
import cadquery as cq,pathlib,sys,json,hashlib,itertools
R=pathlib.Path(__file__).resolve().parent;D=R.parent;src=pathlib.Path(sys.argv[1]);sha=hashlib.sha256(src.read_bytes()).hexdigest();A=cq.Assembly.load(str(src),'XBF');old={n:o.obj.moved(o.loc)for n,o in A.objects.items()if o.obj is not None}
prior=json.loads((D/'integrated-power-study/mechanical-fit.json').read_text());assert prior['native_sha256']==sha and not prior['native_collisions'] and not prior['retained_board_collisions']
def box(v):return cq.Workplane().box(v[3]-v[0],v[4]-v[1],v[5]-v[2],centered=False).translate(v[:3]).val()
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
def contained(a,b):return all(a[i]>=b[i]-1e-6 and a[i+3]<=b[i+3]+1e-6 for i in range(3))
new={};covered={};todo={};hits={};boardhits={}
groups=prior['integrated_envelopes']
for group in ('central','auxiliary'):
 a=json.loads((R/group/'parts.json').read_text())
 for r in a:
  if r['source_group']!='INTERLOCK_A3' or not r['h']:continue
  w,d,h=r['w'],r['d'],r['h'];gx,gy=r['gx'],r['gy'];v=[gx-w/2,gy-d/2,13.6,gx+w/2,gy+d/2,13.6+h];n=group+'_'+r['ref'];new[n]=v
  cov=next((g for g,b in groups.items()if not g.endswith('_PCB') and contained(v,b)),None)
  if cov:covered[n]=cov
  else:todo[n]=box(v)
# Current panel optional: preserve original position/outline. Native PD service placeholder deliberately overlaps.
panel=R/'panel'/'panel-parts.json'
if panel.exists():
 for r in json.loads(panel.read_text()):
  if not r['h']:continue
  w,d,h=r['w'],r['d'],r['h'];w,d=(d,w)if r['angle']%180 else (w,d)
  z=15.07-h if r['side']=='B' else 16.67
  v=[14-r['y']-d/2,112+r['x']-w/2,z,14-r['y']+d/2,112+r['x']+w/2,z+h]
  n='panel_'+r['ref'];new[n]=v
  if r['ref']=='J1':assert v==json.loads((D/'pd-source-study/mechanical-fit.json').read_text())['panel_receptacle_envelope'] or all(abs(x-y)<1e-8 for x,y in zip(v,json.loads((D/'pd-source-study/mechanical-fit.json').read_text())['panel_receptacle_envelope']))
  b=prior['retained_board_boxes']['PD_panel_A2']
  if contained(v,b):covered[n]='PD_panel_A2'
  else:todo[n]=box(v)
 # Nominal 1mm height reserved at direct metal lands for solder, no wire route; check local actual component bodies.
 for r in json.loads(panel.read_text()):
  if not r['ref'].startswith('TP'):continue
  w,d=r['w'],r['d'];w,d=(d,w)if r['angle']%180 else(w,d)
  v=[14-r['y']-d/2,112+r['x']-w/2,14.07,14-r['y']+d/2,112+r['x']+w/2,15.07]
  n='panel_solder_'+r['ref'];new[n]=v;covered[n]='nominal below panel' if contained(v,prior['retained_board_boxes']['PD_panel_A2']) else 'pending';g=box(v)
  for k,q in new.items():
   if k.startswith('panel_') and not k.startswith('panel_solder_') and (a:=overlap(g,box(q)))>.001:boardhits[n+' : '+k]=round(a,6)
# Conservative union-bounding box gate for each physical group; if the larger enclosing box
# is collision-free this proves every contained component is collision-free. Otherwise fall back individually.
clusters={}
for n in todo:
 k='central' if n.startswith('central_') else 'auxiliary' if n.startswith('auxiliary_') else 'panel'
 if k=='auxiliary' and n=='auxiliary_C835':k='auxiliary_bulk'
 clusters.setdefault(k,[]).append(n)
broad={}
def check(n,g):
 h={k:round(v,6)for k,q in old.items()if not(n.startswith('panel')and k=='PD_SERVICE_VOLUME') and (v:=overlap(g,q))>.001}
 hh={}
 for k,q in prior['retained_board_boxes'].items():
  if n.startswith('panel') and k=='PD_panel_A2':continue
  if (v:=overlap(g,box(q)))>.001:hh[k]=round(v,6)
 return h,hh
for group,names in clusters.items():
 a=[new[n]for n in names];v=[min(z[i] for z in a)for i in range(3)]+[max(z[i]for z in a)for i in range(3,6)]
 h,hh=check(group,box(v));broad[group]={'box':v,'contains':names,'native_collisions':h,'other_board_collisions':hh}
 print('conservative enclosing box',group,h,hh,flush=True)
 if not h and not hh:
  for n in names:covered[n]='actual broad box '+group
 else:
  for n in names:
   h,hh=check(n,todo[n])
   if h:hits[n]=h
   for k,v in hh.items():boardhits[n+' : '+k]=v
   print(n,h,hh,flush=True)
d={'native_sha256':sha,'native_parts':len(old),'new_component_boxes':new,'covered_by_previous_actual_zero_collision_envelope':covered,'actual_conservative_group_checks':broad,'individually_checked':[n for n in todo if n not in covered],'native_collisions':hits,'panel_solder_or_other_board_collisions':boardhits,'note':'All inherited original PCB footprints/outline from A2; actual new nominal component bodies or prior verified containing envelopes. Direct-wire lands only, no qualified cable path, insulation, assembly or thermal.'}
(R/'mechanical-fit.json').write_text(json.dumps(d,indent=2)+'\n');print(len(new),len(covered),len(todo),hits,boardhits);assert not hits and not boardhits
