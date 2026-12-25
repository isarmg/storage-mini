#!/usr/bin/env python3
import cadquery as cq,pathlib,sys,json,hashlib
R=pathlib.Path(__file__).resolve().parent; src=pathlib.Path(sys.argv[1])
A=cq.Assembly.load(str(src),'XBF');old={n:o.obj.moved(o.loc) for n,o in A.objects.items() if o.obj is not None}
def box(x,y,z,dx,dy,dz):return cq.Workplane().box(dx,dy,dz,centered=False).translate((x,y,z)).val()
def bb(g):
 b=g.BoundingBox();return [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
def hit(g,objects):return {n:v for n,h in objects.items() if (v:=overlap(g,h))>.001}
x,y,z=105.5,80,12
new={'PCB':box(x,y,z,28,38,1.6)}
for a in json.loads((R/'parts.json').read_text()):
 if a['h']:new[a['ref']]=box(x+a['x']-a['w']/2,y+a['y']-a['d']/2,z+1.6,a['w'],a['d'],a['h'])
prev={'LV':box(35,80,12,70,60,6),'PD_power':box(56,150,23,75,14.2,55),'PD_panel':box(3.5,112,13.32,10.5,26,6.61),'12_to_3V3':box(35,143,12,24,16,6),'48_to_12_Low':box(61,149,12,36,26,6.4),'48_to_12_C8':box(64.25,164.75,13.6,8.5,8.5,10.5),'reverse_guard':box(101,149,12,28,16,3.9)}
# Test conservative low rectangular envelope and actual tall C8 reserve as two exact BRep intersections.
envelopes={'low_all':box(x,y,z,28,38,7.7),'C17':new['C17']}
def within(g,h):
 a,b=bb(g),bb(h);return all(a[i]>=b[i]-1e-6 and a[i+3]<=b[i+3]+1e-6 for i in range(3))
assert all(within(g,envelopes['low_all']) for n,g in new.items() if n!='C17')
d={'native_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'original_part_count':len(old),'placement':{'x':x,'y':y,'z':z},'body_bounds':{n:bb(g) for n,g in new.items()},'old_collisions':{n:v for n,g in envelopes.items() if(v:=hit(g,old))},'A1_board_collisions':{n:v for n,g in new.items() if(v:=hit(g,prev))},'note':'Nominal conservative body boxes, no vendor STEP/harness, mounting or thermal qualification.'}
print(json.dumps(d,indent=2));(R/'mechanical-fit.json').write_text(json.dumps(d,indent=2)+'\n');assert not d['old_collisions'] and not d['A1_board_collisions']
