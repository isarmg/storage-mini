#!/usr/bin/env python3
"""Actual native assembly, conservative board upper envelope, no changes to dock geometry."""
import cadquery as cq, pathlib,sys,json,hashlib
src=pathlib.Path(sys.argv[1]);a=cq.Assembly.load(str(src),'XBF')
p={n:o.obj.moved(o.loc) for n,o in a.objects.items() if o.obj is not None}
def box(x,y,z,dx,dy,dz):return cq.Workplane().box(dx,dy,dz,centered=False).translate((x,y,z)).val()
def bounds(g):
 b=g.BoundingBox();return [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
def fit(g):
 b=g.BoundingBox();hit={}
 for n,h in p.items():
  c=h.BoundingBox()
  if any([b.xmin>=c.xmax,b.xmax<=c.xmin,b.ymin>=c.ymax,b.ymax<=c.ymin,b.zmin>=c.zmax,b.zmax<=c.zmin]):continue
  v=g.intersect(h).Volume()
  if v>.001:hit[n]=v
 return hit
board=box(35,80,12,70,60,1.6); envelope=box(35,80,12,70,60,6.0)
data={'xbf_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'unchanged_native_parts':len(p),'board_bounds':bounds(board),'entire_control_board_upper_envelope_bounds':bounds(envelope),'board_intersections':fit(board),'envelope_intersections':fit(envelope)}
assert not data['board_intersections'] and not data['envelope_intersections']
# Manufacturer PMP41115 board + max advertised 14mm: nominal axis-aligned probe,
# not a derived circuit layout or approval to place heat sources near compressor.
tests=[]
for name,b in [('above_QX_shell',box(27,89,82.5,97.99,42.49,14)),('beneath_QX_shell',box(28,90,11.5,97.99,42.49,14)),('back_upper',box(28,145,82.5,97.99,42.49,14)),('back_mid',box(28,145,70,97.99,42.49,14)),('rotate_above_QX',box(33,78,82.5,42.49,97.99,14))]:
 tests.append({'position':name,'bounds_mm':bounds(b),'native_intersections_mm3':fit(b)})
data['PMP41115_nominal_reference_fit_probes']=tests
data['note']='Only sampled nominal placements, no optimized fit proof; reference 97.99×42.49 board in TI layer plot, 14mm overall presentation. Not a validated source-only design; no mounting, harness, thermal clearance or mains insulation approval.'
pathlib.Path('mechanical-fit.json').write_text(json.dumps(data,indent=2)+'\n')
print(json.dumps(data,indent=2))
