"""Independent native STEP roundtrip and preserved assembly source inventory."""
from pathlib import Path
import json,tempfile,zipfile,hashlib
import cadquery as cq
H=Path(__file__).resolve().parent;R=H.parents[2]
def geom(a,n):q=a.objects[n];return q.obj.moved(q.loc)
def sig(s):
 b=s.BoundingBox()
 return (len(s.Solids()),s.Volume(),[b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax])
def compare(a,b):
 assert a[0]==b[0] and abs(a[1]-b[1])<.01 and max(abs(x-y) for x,y in zip(a[2],b[2]))<.00003,(a,b)
with tempfile.TemporaryDirectory() as t:
 with zipfile.ZipFile(H.parent/'BTB30-CAD.zip') as q:
  for name in ('BTB30-122-VC-three-bridge-stack.step','BTB30-front-power-corridors-partial.step'):
   (Path(t)/name).write_bytes(q.read(name))
 a=cq.Assembly.importStep(str(Path(t)/'BTB30-122-VC-three-bridge-stack.step'));p=cq.Assembly.importStep(str(Path(t)/'BTB30-front-power-corridors-partial.step'))
b=cq.Assembly.importStep(str(H/'unified-copper-frames-full-stack.step'))
old=[n for n,o in a.objects.items() if o.obj is not None and not n.startswith('copper_independent_bridge_')]
for n in old:compare(sig(geom(a,n)),sig(geom(b,n)))
pow=['power_vertical_and_bends_only_'+str(i) for i in (1,2,3)]
for n in pow:compare(sig(geom(p,n)),sig(geom(b,n)))
assert not any(n.startswith('copper_independent_bridge_') for n in b.objects)
areas=[];film_areas=[]
for i in (1,2,3):
 q=geom(b,'unified_copper_frame_bay_'+str(i));assert len(q.Solids())==1 and q.isValid()
 part=cq.importers.importStep(str(H/f'copper-frame-bay-{i}.step')).solids().vals()[0];compare(sig(q),sig(part))
 areas.append(q.Volume()/3.8)
 for j in (1,2):
  f=geom(b,f'PCM_bay_{i}_face_{j}');assert f.isValid() and abs(f.Volume()/.1-areas[-1])<.002;film_areas.append(f.Volume()/.1)
lid=geom(b,'actual_124mm_top_lid_Z48_50');orig=cq.importers.importStep(str(R/'mechanical/enclosure/SM128-L50-top-lid.step')).solids().vals()[0].translate(cq.Vector(0,0,48));compare(sig(lid),sig(orig))
assert all(abs(x-areas[0])<.002 for x in areas)
r=dict(preserved_named_objects=len(old),preserved_partial_power_objects=len(pow),new_actual_one_piece_frames=3,film_parts=6,source_124mm_lid_preserved=True,reopened_solids=len(b.toCompound().Solids()),actual_area_mm2=areas,film_area_mm2=film_areas)
files=['unified-copper-frames-full-stack.step']+[f'copper-frame-bay-{i}.step' for i in (1,2,3)]
hashes={n:hashlib.sha256((H/n).read_bytes()).hexdigest() for n in files}
manifest=''.join(f'{hashes[n]}  {n}\n' for n in files)
(H/'STEP-SHA256SUMS').write_text(manifest)
with zipfile.ZipFile(H/'unified-bridge-CAD.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for n in files+['STEP-SHA256SUMS']:z.write(H/n,n)
with zipfile.ZipFile(H/'unified-bridge-CAD.zip') as z:
 assert z.testzip() is None
 for n in files:assert hashlib.sha256(z.read(n)).hexdigest()==hashes[n]
r.update(step_sha256=hashes,archive_crc_and_hash_ok=True)
(H/'export-check.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
