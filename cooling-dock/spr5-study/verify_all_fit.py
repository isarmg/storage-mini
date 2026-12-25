#!/usr/bin/env python3
"""Actual unchanged native dock assembly intersected with conservative board boxes."""
import cadquery as cq,pathlib,sys,json,hashlib,itertools
R=pathlib.Path(__file__).resolve().parent;src=pathlib.Path(sys.argv[1]);A=cq.Assembly.load(str(src),'XBF')
old={n:o.obj.moved(o.loc) for n,o in A.objects.items() if o.obj is not None}
def box(x,y,z,dx,dy,dz):return cq.Workplane().box(dx,dy,dz,centered=False).translate((x,y,z)).val()
def bb(g):
 b=g.BoundingBox();return [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
prev={'LV':box(35,80,12,70,60,6),'PD_power':box(56,150,23,75,14.2,55),'PD_panel_A2_replaces_A1':box(3.5,112,13.32,10.5,26,6.61),'12_to_3V3':box(35,143,12,24,16,6),'48_to_12_Low':box(61,149,12,36,26,6.4),'48_to_12_C8':box(64.25,164.75,13.6,8.5,8.5,10.5),'reverse_guard':box(101,149,12,28,16,3.9)}
configs={'SPR5':('.',105.5,80,28,38,7.7),'VBUS_GATE':('vbus-gate',105.5,120,36,28,3.0),'PD_HOLD':('pd-hold',35,162,24,28,4.0),'PP5V_GUARD':('pp5v-guard',68,178,28,17,4.2)}
new={}; bodies={}
for n,(p,x,y,w,d,high) in configs.items():
 P=json.loads((R/p/'parts.json').read_text())
 g=box(x,y,12,w,d,high);new[n+'_low']=g
 for a in P:
  if not a['h']:continue
  wi,di=a['w'],a['d']
  if a.get('angle',0)%180==90:wi,di=di,wi
  body=box(x+a['x']-wi/2,y+a['y']-di/2,13.6,wi,di,a['h'])
  b=bb(body);bases=bb(g)
  assert all(b[i]>=bases[i]-1e-6 and b[i+3]<=bases[i+3]+1e-6 for i in [0,1]),(n,a['ref'],b,bases)
  bodies[n+'_'+a['ref']]=b
  if b[5]>bases[5]+1e-6:new[n+'_'+a['ref']]=body
coll_old={}
for n,g in new.items():
 print('actual old intersection',n,flush=True)
 hits={a:v for a,h in old.items() if (v:=overlap(g,h))>.001}
 if hits:coll_old[n]=hits
coll_prev={(n+' : '+m):v for n,g in new.items() for m,h in prev.items() if (v:=overlap(g,h))>.001}
coll_new={}
for (n,g),(m,h) in itertools.combinations(new.items(),2):
 if any(n.startswith(k+'_') and m.startswith(k+'_') for k in configs):continue
 if (v:=overlap(g,h))>.001:coll_new[n+' : '+m]=v
out={'native_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'original_part_count':len(old),'old_board_boxes':{n:bb(g) for n,g in prev.items()},'candidate_board_boxes':{n:bb(g) for n,g in new.items()},'new_component_boxes':bodies,'native_collisions':coll_old,'previous_board_collisions':coll_prev,'new_board_collisions':coll_new,'note':'Conservative nominal component boxes. Panel A2 replaces A1; all four new study PCBs are separate. No connectors, cabling, mounting, tolerances or thermal proof.'}
(R/'combined-mechanical-fit.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:out[k] for k in ['native_collisions','previous_board_collisions','new_board_collisions','candidate_board_boxes']},indent=2))
assert not coll_old and not coll_prev and not coll_new
