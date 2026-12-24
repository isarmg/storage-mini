"""Read actual A4 KiCad geometry and formal A2/P7 STEP envelopes; replace only carriers.
Nominal local fit, not full assembly or fabrication qualification.
"""
import cadquery as cq
import json
from pathlib import Path
R=Path(__file__).resolve().parents[2]
H=Path(__file__).resolve().parent
geo=json.loads((R/'storage/pcb/m2-a4-geometry.json').read_text())
def prism(poly,z,h):
    return cq.Workplane('XY').workplane(offset=z).polyline([tuple(q) for q in poly]).close().extrude(h).val()
def board(z):
    s=prism(geo['outer'],z,.8)
    for h in geo['holes']:s=s.cut(prism(h,z-.1,1))
    assert s.isValid() and len(s.Solids())==1
    return s
def bounds(s):
    b=s.BoundingBox();return (b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)
def fmt(x):return round(x,6)
def intersect(a,b):return fmt(a.intersect(b).Volume())
def distance(a,b):return fmt(a.distance(b))
old=cq.importers.importStep(str(H/'A2-local-flex.step')).solids().vals()
p7=cq.importers.importStep(str(R/'mechanical/enclosure/P7/SM128-P7-fit-study.step')).solids().vals()
assert len(old)==10 and len(p7)==4
assert all(abs(bounds(a)[4]-z)<.001 and abs(bounds(a)[5]-(z+.8))<.001 for a,z in zip(old[:2],(33,42)))
assert all(abs(bounds(s)[5]-27.65)<.001 for s in p7[2:])
carriers=[board(z) for z in (33,42)]
overlap=[[intersect(a,b) for b in old[2:]+p7] for a in carriers]
gaps=[[distance(a,b) for b in p7[2:]] for a in carriers]
rail_gap=[[distance(a,b) for b in old[2:4]] for a in carriers]
assert all(v==0 for row in overlap for v in row),(overlap,gaps)
assert min(v for row in gaps for v in row)>=5.35
assert min(v for row in rail_gap for v in row)>=.64
asm=cq.Assembly(name='SM128 A4 continuous rear board / local assembly')
for i,a in enumerate(carriers):asm.add(a,name=f'A4_carrier_{i+1}',color=cq.Color(.10,.4,.25))
names=['front_bridge','rear_bridge','lower_flex','lower_stiffener','upper_flex','upper_stiffener','lower_mate','upper_mate']
for i,(s,n) in enumerate(zip(old[2:],names)):
    c=cq.Color(.76,.45,.21) if i<2 else cq.Color(.92,.65,.1) if i in (2,4) else cq.Color(.36,.29,.18)
    asm.add(s,name=n,color=c)
dst=H/'A4-local-flex.step'
asm.save(str(dst))
parts=cq.importers.importStep(str(dst)).solids().vals()
assert len(parts)==10 and all(s.isValid() and s.Volume()>0 for s in parts)
assert sorted(fmt(s.Volume()) for s in parts)==sorted(fmt(s.Volume()) for s in carriers+old[2:])
res={'status':'nominal_local_fit_only','board_z_mm':[33,42],'board_volumes_mm3':[fmt(s.Volume()) for s in carriers],
     'intersections_with_A2_nonboard_parts_and_P7_solids_mm3':overlap,
     'other_part_order':names+['P7_housing','P7_mainboard','P7_USB_C_left_nominal','P7_USB_C_right_nominal'],
     'USB_C_clearances_mm':gaps,'bridge_clearances_mm':rail_gap,'step_reopened_solids':len(parts),
     'P7_USB_models_are_nominal_envelopes':True}
print(json.dumps(res,indent=2,sort_keys=True))
