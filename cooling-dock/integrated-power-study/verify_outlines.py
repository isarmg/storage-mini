"""Exact rounded mechanical substrate envelopes, exported STEP and read back."""
import cadquery as cq,json,pathlib,hashlib
from outline_geometry import solid,RADIUS
R=pathlib.Path(__file__).resolve().parent
shapes={f:solid(cq,json.loads((R/f/'outline.json').read_text())['polygon'])for f in ('central','auxiliary')}
def bb(s):
 b=s.BoundingBox();return [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
for n,s in shapes.items():assert s.isValid() and len(s.Solids())==1
dst=R/'integrated-substrate-envelopes.step';a=cq.Assembly()
for n,s in shapes.items():a.add(s,name=n)
a.save(str(dst),exportType='STEP');b=cq.Assembly.importStep(str(dst));actual={n:o.obj.moved(o.loc)for n,o in b.objects.items()if o.obj is not None}
assert set(actual)==set(shapes)
for n,s in actual.items():assert s.isValid() and abs(s.Volume()-shapes[n].Volume())<1e-5 and max(abs(x-y)for x,y in zip(bb(s),bb(shapes[n])))<1e-6
r=shapes['central'].distance(shapes['auxiliary']);assert r>=.999999
d=dict(radius_mm=RADIUS,nominal_board_gap_mm=r,substrate_thickness_mm=1.6,board_bounds={n:bb(s)for n,s in actual.items()},volumes_mm3={n:s.Volume()for n,s in actual.items()},all_readback_valid=True,readback_solid_count=2,note='Conservative un-drilled exact outline envelopes. Existing mounting holes exist in actual KiCad; this exchange envelope omits holes/attachment details; nominal clearance not production tolerances.')
(R/'outline-step-validation.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
