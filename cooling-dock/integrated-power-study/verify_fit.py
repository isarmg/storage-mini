#!/usr/bin/env python3
import cadquery as cq,pathlib,sys,json,hashlib,itertools
from outline_geometry import solid,RADIUS
R=pathlib.Path(__file__).resolve().parent;src=pathlib.Path(sys.argv[1]);A=cq.Assembly.load(str(src),'XBF');old={n:o.obj.moved(o.loc) for n,o in A.objects.items() if o.obj is not None}
def box(x,y,z,dx,dy,dz):return cq.Workplane().box(dx,dy,dz,centered=False).translate((x,y,z)).val()
def bb(g):
 b=g.BoundingBox();return [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
keep={'PD_power_vertical_A1':box(56,150,23,75,14.2,55),'PD_panel_A2':box(3.5,112,13.32,10.5,26,6.61)}
# Reuse conservative verified group envelopes for unchanged prior functional blocks. New parts checked separately.
groups={'CTRL':box(35,80,13.6,70,60,4.4),'SPR':box(105.5,80,13.6,28,38,6.1),'GATE':box(105.5,120,13.6,36,28,1.4),'AUX3':box(35,143,13.6,24,16,4.4),'AUX48':box(61,149,13.6,36,26,4.8),'HOLD':box(35,162,13.6,24,28,2.4),'REV':box(101,149,13.6,28,16,2.3),'EFUSE':box(68,178,13.6,28,17,2.6)}
new={}; owners={};part_boxes={};outline={}
for folder in ['central','auxiliary']:
 P=json.loads((R/folder/'parts.json').read_text());O=json.loads((R/folder/'outline.json').read_text());outline[folder]=O['polygon']
 base=solid(cq,O['polygon']);assert base.isValid()
 new[folder+'_PCB']=base;owners[folder+'_PCB']=folder
 for g in O['prior_groups']:
  new[g]=groups[g];owners[g]=folder
 for a in P:
  if not a['h']:continue
  g=box(a['gx']-a['w']/2,a['gy']-a['d']/2,13.6,a['w'],a['d'],a['h'])
  part_boxes[a['ref']]=bb(g)
  if a['source_group']=='NEW' or a['h']+13.6>bb(groups[a['source_group']])[5]+1e-6:
   new[a['ref']]=g;owners[a['ref']]=folder
  # footprint and pads independently DRC; verify geometric body support on actual board
  foot=box(a['gx']-a['w']/2,a['gy']-a['d']/2,12,a['w'],a['d'],1.6)
  if a['source_group']!='CTRL': assert foot.Volume()-overlap(foot,base)<.01,(folder,a['ref'],'body over PCB edge')
oldcoll={};keepcoll={};newcoll={}
cache=json.loads(pathlib.Path(sys.argv[2]).read_text()) if len(sys.argv)>2 else None
if cache:
 assert cache['native_sha256']==hashlib.sha256(src.read_bytes()).hexdigest() and cache['original_part_count']==len(old)
 assert cache['component_boxes']==part_boxes
 assert cache['retained_board_boxes']=={n:bb(g)for n,g in keep.items()}
 assert all(cache['integrated_envelopes'][n]==bb(g)for n,g in new.items()if not n.endswith('_PCB'))
 assert not cache['native_collisions'] and not cache['retained_board_collisions']
for n,g in new.items():
 if cache and not n.endswith('_PCB'):continue
 print('actual XBF overlap check',n,flush=True)
 hit={k:v for k,h in old.items() if(v:=overlap(g,h))>.001}
 if hit:oldcoll[n]=hit
 hit={k:v for k,h in keep.items() if(v:=overlap(g,h))>.001}
 if hit:keepcoll[n]=hit
for (n,g),(m,h) in itertools.combinations(new.items(),2):
 if owners[n]!=owners[m] and(v:=overlap(g,h))>.001:newcoll[n+' : '+m]=v
d=dict(native_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),original_part_count=len(old),outline=outline,outline_fillet_radius_mm=RADIUS,retained_board_boxes={n:bb(g) for n,g in keep.items()},integrated_envelopes={n:bb(g) for n,g in new.items()},component_boxes=part_boxes,native_collisions=oldcoll,retained_board_collisions=keepcoll,between_integrated_boards=newcoll,notes=['Original 93 native pieces unchanged; two new board shapes plus conservative component envelopes.','Nominal clearance only; mounting, cabling, board flex, enclosure and component tolerances remain unqualified.'])
(R/'mechanical-fit.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps({k:d[k] for k in ['native_collisions','retained_board_collisions','between_integrated_boards']},indent=2));assert not oldcoll and not keepcoll and not newcoll
