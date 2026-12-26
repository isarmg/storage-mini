"""Generate the independent A43 and A25 projects, preserving both native inputs."""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
H = ROOT.parent / "electrical/mainboard"
D = ROOT.parent / "cooling-dock"
A23, A25 = D / "control-wdo-a23", D / "control-placement-a25"
HOST, HOST_NEW = "SM128-mainboard", "SM128-mainboard-A43"
DOCK, DOCK_NEW = "DOCK-CENTRAL-WDO-A23", "DOCK-CENTRAL-PLACEMENT-A25"
PAIRS = {"host": (H/HOST,H/HOST_NEW), "dock": (A23/DOCK,A25/DOCK_NEW)}

def read(path):
    return path.read_text(encoding="utf-8-sig")

def write(path, text):
    path.write_bytes(text.encode("utf-8"))

def dump(path, data):
    write(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")

def table(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def rows(name):
    data = table(ROOT/(name+"-moves.csv"))
    moves = {q["ref"]:q for q in data}
    assert len(moves)==len(data) and all(re.fullmatch(r"(?:C|R|FB)\d+",r) for r in moves)
    return moves

def at(q, origin=0):
    return tuple(round(float(q[k])-origin,6) for k in ("x","y"))

def translate(source,moves):
    # Only two coordinates change per footprint. Keep the original pad and copper records.
    pieces = source.split(b"\n\t(footprint ")
    found = set()
    for i in range(1,len(pieces)):
        block = pieces[i]
        r = re.search(rb'\n\t\t\(property "Reference" "([^"]+)"',block)[1].decode()
        if r not in moves:
            continue
        q = moves[r]
        match = re.search(rb'\n\t\t\(at ([-.\d]+) ([-.\d]+)',block)
        assert match and r not in found
        for k,v in zip(("old_x","old_y"),match.groups()):
            assert abs(float(q[k])-float(v)) <= .0000011,(r,k,v)
        coords = " ".join(f"{n:.6f}".rstrip("0").rstrip(".") for n in at(q))
        pieces[i] = block[:match.start(1)]+coords.encode()+block[match.end(2):]
        found.add(r)
    assert found == set(moves)
    return b"\n\t(footprint ".join(pieces)

def export_table(path, data, cols=None):
    with path.open("w",newline="",encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f,fieldnames=cols or data[0].keys(),extrasaction="ignore",lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)

def generate():
    A25.mkdir(exist_ok=True)
    for name,(src,dst) in PAIRS.items():
        old = src.with_suffix(".kicad_pcb").read_bytes()
        dst.with_suffix(".kicad_pcb").write_bytes(translate(old,rows(name)))
        pro = read(src.with_suffix(".kicad_pro"))
        pro = re.sub(r'"filename": "[^"]+\.kicad_pro"', f'"filename": "{dst.name}.kicad_pro"', pro)
        if name=="dock":
            pro = pro.replace("DOCK-CENTRAL-PP3-A4",DOCK_NEW)
        write(dst.with_suffix(".kicad_pro"),pro)
    (H/(HOST_NEW+".kicad_dru")).write_bytes((H/(HOST+".kicad_dru")).read_bytes())
    host = rows("host")
    meta = json.loads(read(H/"placement.json"))
    meta["revision"] = "HX470-P7-A43-UNROUTED"
    for item in meta["components"]:
        r = item["ref"]
        if r in host:
            assert item["side"]=="B"
            item["x"],item["y"] = at(host[r],75)
    dump(H/"a43-placement.json",meta)
    for src,dst,key,x,y in [
        ("a40-placement-bom.csv","a43-placement-bom.csv","reference","x_mm","y_mm"),
        ("placement-review.csv","a43-placement-review.csv","ref","x","y")]:
        data = table(H/src)
        assert len(data)==675
        for item in data:
            r = item[key]
            if r in host:
                item[x],item[y] = at(host[r],75)
                if "status" in item:
                    item["status"] = "A43 placement only | " + item["status"]
        export_table(H/dst,data)
    dock = rows("dock")
    parts = json.loads(read(A23/"parts.json"))
    for item in parts:
        if item["ref"] in dock:
            item["x"],item["y"] = at(dock[item["ref"]])
            item["gx"] = round(item["x"]+35,6)
            item["gy"] = round(item["y"]+80,6)
    dump(A25/"parts.json",parts)
    export_table(A25/"placement.csv",[{"side":"F",**q} for q in parts],
                 "ref side x y angle gx gy w d h source_group footprint value dnp".split())
    sch = read(A23/(DOCK+".kicad_sch")).replace(DOCK,DOCK_NEW)
    sch = sch.replace("A23 WDO input diagnostics","A25 placement, A23 circuit").replace('"CONTROL-WDO-A23"','"CONTROL-PLACEMENT-A25"')
    write(A25/(DOCK_NEW+".kicad_sch"),sch)
    lib = read(A23/"fp-lib-table").replace("/usr/share/kicad/footprints/","$"+"{KICAD10_FOOTPRINT_DIR}/")
    write(A25/"fp-lib-table",lib)

if __name__=="__main__":
    generate()
