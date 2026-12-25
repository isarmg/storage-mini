#!/usr/bin/env python3
"""Independent nominal board and mated power connector envelope versus actual unchanged native assembly."""
import cadquery as cq,pathlib,sys,json,hashlib,itertools
R=pathlib.Path(__file__).resolve().parent;src=pathlib.Path(sys.argv[1]);A=cq.Assembly.load(str(src),'XBF')
old={n:o.obj.moved(o.loc) for n,o in A.objects.items() if o.obj is not None}
def box(x,y,z,dx,dy,dz):return cq.Workplane().box(dx,dy,dz,centered=False).translate((x,y,z)).val()
def bb(v):
 b=v.BoundingBox();return [round(x,6) for x in (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)]
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
new={'power_PCB':box(56,150,23,75,1.6,55)}
for a in json.loads((R/'parts.json').read_text()):
 if not a['h']:continue
 w,d,h=a['w'],a['d'],a['h']; w,d=(d,w) if int(a['angle'])%180 else (w,d)
 new['power_'+a['ref']]=box(56+a['x']-w/2,151.6,23+a['y']-d/2,w,h,d)
# Use separate conservative plug/bend risk envelopes, not functional wiring. 
for n,v in {'J3_mated_plug':(67.5,151.6,75.95,10,7.5,9),'J3_cable_bend':(67.5,151.6,84.95,10,7.5,10),'J4_mated_plug':(112.5,151.6,75.95,10,7.5,9),'J4_cable_bend':(112.5,151.6,84.95,10,7.5,10)}.items():new[n]=box(*v)
previous=json.loads((R.parent/'integrated-power-study/mechanical-fit.json').read_text())
shared={n:box(v[0],v[1],v[2],v[3]-v[0],v[4]-v[1],v[5]-v[2]) for n,v in previous['integrated_envelopes'].items()}
hits={};sharedhits={}
oldfit=json.loads((R.parent/'pd-source-study/mechanical-fit.json').read_text())
assert oldfit['native_sha256']==hashlib.sha256(src.read_bytes()).hexdigest() and not oldfit['power_envelope_intersections']
maxb=oldfit['power_max_envelope_bounds']
contained={}
for n,g in new.items():
 b=bb(g)
 if n.startswith('power_') and all(b[i]>=maxb[i]-1e-6 and b[i+3]<=maxb[i+3]+1e-6 for i in range(3)):
  contained[n]=b;continue
 h={k:round(v,6) for k,o in old.items()if not (n.startswith('panel_') and 'PD' in k and 'SERVICE' in k) and (v:=overlap(g,o))>.001}
 if h:hits[n]=h
 h={k:round(v,6) for k,o in shared.items()if(v:=overlap(g,o))>.001}
 if h:sharedhits[n]=h
 print(n,hits.get(n,{}),sharedhits.get(n,{}),flush=True)
ownhits={}
for n,g in new.items():
 if not n.startswith('J'):continue
 h={k:round(v,6) for k,o in new.items() if k.startswith('power_') and k!='power_'+n[:2] and (v:=overlap(g,o))>.001}
 if h:ownhits[n]=h
d={'native_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'native_parts':len(old),'boxes':{n:bb(g)for n,g in new.items()},'original_verified_envelope':maxb,'contained_power_components':contained,'native_collisions':hits,'other_board_conservative_collisions':sharedhits,'own_board_nonmating_collision':ownhits,'note':'No cable or production clearance approval. Plug and bend envelope conditional, no actual wire geometry.'}
(R/'mechanical-fit.json').write_text(json.dumps(d,indent=2)+'\n')

assert not hits and not sharedhits and not ownhits and len(contained)==len(new)-4
