"""Check moved A25 component volumes using the retained mechanical assembly."""
from pathlib import Path
import hashlib
import json
import lzma
import tempfile
import cadquery as cq
from build import ROOT,D,A25,dump,read,rows

def get(name):
    return json.loads(read(D/name))

def block(v):
    return cq.Workplane("XY",origin=tuple(v[:3])).box(
        v[3]-v[0],v[4]-v[1],v[5]-v[2],centered=False).val()

def intersection(a,b):
    x,y=a.BoundingBox(),b.BoundingBox()
    if (x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or
        x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax):
        return 0
    return a.intersect(b).Volume()

source = D/"cad/studies/studio-dock-g4-tangent-15mm-40rows-study.xbf.xz"
raw = lzma.decompress(source.read_bytes())
sha = hashlib.sha256(raw).hexdigest()
base = get("integrated-power-study/mechanical-fit.json")
assert sha == base["native_sha256"]
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)/"dock.xbf"
    path.write_bytes(raw)
    assembly = cq.Assembly.load(str(path),"XBF")
    native = {k:s.obj.moved(s.loc) for k,s in assembly.objects.items() if s.obj is not None}
assert len(native)==93 and all(s.isValid() for s in native.values())
print("Loaded original assembly",len(native),flush=True)
tools = {k:block(v) for k,v in base["retained_board_boxes"].items()}
tools["J111"] = block(get("control-j111-a21/mechanical-fit.json")["new_top"]["combined"]["bbox"])
for folder,refs in [("control-fanout-a20",("J107","J108")),("control-connectors-a17",("J109","J110"))]:
    doc = get(folder+"/mechanical-fit.json")
    assert doc["native_sha256"]==sha
    for r in refs:
        for j,v in enumerate(doc["fixed_connector_envelopes"][r]):
            tools[r+str(j)] = block(v)
for r,entries in get("control-connectors-a15/vertical-fit.json")["connectors"].items():
    for k,v in entries.items():
        if isinstance(v,dict) and "envelope" in v and (
            (r=="J118" and k.startswith("top_")) or (r=="J119" and k=="old_side_plug")):
            tools[r+k]=block(v["envelope"])
parts = {a["ref"]:a for a in json.loads(read(A25/"parts.json"))}
for r,a in parts.items():
    if r.startswith("TP"):
        tools[r] = cq.Workplane("XY",origin=(a["gx"],a["gy"],13.6)).circle(.75).extrude(25).val()
result={}
for r in rows("dock"):
    q=parts[r]
    assert q.get("side","F")=="F" and q["h"]>0 and q["angle"]%180==0
    x,y=q["gx"],q["gy"]
    w,d=q["w"]/2,q["d"]/2
    bounds=[x-w,y-d,13.6,x+w,y+d,13.6+q["h"]]
    shape=block(bounds)
    hits={k:round(vol,8) for k,v in tools.items() if (vol:=intersection(shape,v))>1e-6}
    result[r]=dict(bbox=bounds,collisions_mm3=hits)
    assert not hits,(r,hits)
changed=cq.Compound.makeCompound([block(q["bbox"]) for q in result.values()])
native_hits={k:round(vol,8) for k,v in native.items() if (vol:=intersection(changed,v))>1e-6}
assert not native_hits,native_hits
dump(ROOT/"dock-fit.json",dict(xbf_sha256=sha,native_objects=len(native),additional_envelopes=sorted(tools),
    all_native_collisions_mm3=native_hits,moved_nominal_bodies=result,scope="Changed parts only. Connector and probe reservations vs new bodies. Existing J119 and TP335/339 limitations retained. No tolerance qualification."))
print("Clear",len(result),"changed bodies")
