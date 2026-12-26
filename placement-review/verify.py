"""Read back native KiCad boards, placements and connectivity, then audit projections."""
import hashlib
import itertools
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path
import pcbnew as pcb
from build import PAIRS, ROOT, H, A23, A25, DOCK, rows, at, read, dump, table, export_table, translate

def uid(a):
    return a.m_Uuid.AsString()

def xy(a):
    pt=a.GetPosition()
    return pt.x/1e6, pt.y/1e6

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def box(f):
    c=f.GetCourtyard(pcb.B_CrtYd if f.IsFlipped() else pcb.F_CrtYd)
    rect=c.BBox() if c.OutlineCount() else f.GetBoundingBox(False,False)
    a,b=rect.GetOrigin(),rect.GetEnd()
    return (a.x/1e6,a.y/1e6,b.x/1e6,b.y/1e6)

def gap(a,b):
    return math.hypot(max(0,a[0]-b[2],b[0]-a[2]),max(0,a[1]-b[3],b[1]-a[3]))

def native(path):
    board=pcb.LoadBoard(str(path))
    c=board.GetConnectivity()
    c.Build(board)
    parts={q.GetReference():q for q in board.GetFootprints()}
    clusters={}
    for r,f in parts.items():
        for p in f.Pads():
            assert uid(p) not in clusters
            clusters[uid(p)]=sorted(uid(x) for x in c.GetConnectedItems(p) if isinstance(x,pcb.PAD))
    return board,parts,clusters

def hpwl(parts):
    nets=defaultdict(list)
    for f in parts.values():
        for p in f.Pads():
            if p.GetNetCode():
                nets[p.GetNetname()].append(xy(p))
    return {k:round(sum(max(v)-min(v) for v in zip(*ps)),6) for k,ps in nets.items()}

def distance(parts,m):
    u,v=parts[m["ref"]],parts[m["target"]]
    def matches(f,n,pin):
        return [xy(p) for p in f.Pads() if p.GetNetname()==n and (not pin or p.GetNumber()==pin)]
    source = matches(u,m["net"],m["from_pin"])
    dest = matches(v,m["net"],m["target_pin"])
    return min(math.dist(a,b) for a in source for b in dest)

def endpoints(path):
    result={}
    for group in re.split(r'\n\t\t\(net\n',read(path))[1:]:
        n=re.search(r'\(name "([^"]+)"\)',group)[1].lstrip('/')
        for key in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)',group):
            result[key]=n
    return result

def high_screen(A,B,moves):
    # A23's classification, retaining isolated and floating-side terminals.
    names=set("""GATE_COMMON_SOURCE GATE_MON_ISO5 GATE_MON_ISO_OK GATE_MON_VLOW_REF
        GATE_MON_VACTIVE_REF HGATE_MON_DIV DGATE_MON_DIV GATE_GATE_Q1 GATE_GATE_Q2
        GATE_DGATE GATE_HGATE GATE_VS_OR GATE_VCAP GATE_CONVERTER_VBUS_ISOLATED
        GATE_PORT_VBUS_ISOLATED GATE_OV_SPLIT GATE_OV_BROAD GATE_DISCH_DRAIN
        GATE_DSEG1 GATE_DSEG2 GATE_DSEG3 PORT_SAFE0_DIV 48V_RAW BAT_48V_GUARDED
        VBUS_RAW PPHV_ISOLATED CTRL_HOST_COM CTRL_HOST_NO CTRL_COMP_COM CTRL_COMP_NO""".split())
    def high(r,p):
        n=p.GetNetname()
        return (n in names or any(s in n for s in ("FLOAT","48V","VBUS")) or
                (r=="U507" and p.GetNumber() in tuple("12345678")))
    def bb(p):
        b=p.GetBoundingBox()
        return tuple(n/1e6 for q in [b.GetOrigin(),b.GetEnd()] for n in (q.x,q.y))
    pads=[(r,p.GetNumber(),bb(p)) for r,f in A.items() for p in f.Pads() if high(r,p)]
    fixed={r for r,_,_ in pads}
    assert (len(fixed),len(pads))==(56,150) and not fixed.intersection(moves)
    data=[]
    for r in moves:
        def closest(board):
            return min((gap(bb(p),b),t,k) for p in board[r].Pads() for t,k,b in pads)
        pre=closest(A)
        post=closest(B)
        # Comparison screen only. This is not a voltage or creepage rating.
        assert post[0]>=min(4.3625,pre[0])-1e-6,(r,pre,post)
        data.append(dict(ref=r,old_gap_mm=round(pre[0],6),old_nearest=pre[1]+"."+pre[2],
                         new_gap_mm=round(post[0],6),new_nearest=post[1]+"."+post[2]))
    export_table(ROOT/"dock-high-clearance.csv",data)
    return min((q["new_gap_mm"],q["ref"],q["new_nearest"]) for q in data)

def audit(name,src,dst):
    moves=rows(name)
    src,dst=[f.with_suffix(".kicad_pcb") for f in (src,dst)]
    assert translate(src.read_bytes(),moves)==dst.read_bytes()
    a,A,c1=native(src)
    b,B,c2=native(dst)
    assert c1==c2 and A.keys()==B.keys()
    assert not a.Zones() and not b.Zones()
    assert {r for r in B if xy(A[r])!=xy(B[r])}==set(moves)
    assert len(list(b.GetTracks()))==(0 if name=="host" else 911)
    assert len(c2)==(6003 if name=="host" else 933)
    assert len(B)==(675 if name=="host" else 290)
    assert len(moves)==(94 if name=="host" else 37)
    if name=="host":
        q=json.loads(read(H/"a43-placement.json"))
        offsets=75
        data=q["components"]
        for f,key,x,y in [("a43-placement-bom.csv","reference","x_mm","y_mm"),("a43-placement-review.csv","ref","x","y")]:
            t=table(H/f)
            assert len(t)==675
            for v in t:
                assert math.dist(xy(B[v[key]]),(float(v[x])+75,float(v[y])+75))<.00001,v[key]
    else:
        offsets=0
        data=json.loads(read(A25/"parts.json"))
        expected={(v["ref"],k):n for v in data for k,n in v["pins"].items()}
        assert {(r,p.GetNumber()):p.GetNetname() for r,f in B.items() for p in f.Pads() if p.GetNetCode()}==expected
        old= endpoints(A23/(DOCK+".net"))
        new= endpoints(Path(sys.argv[1]))
        assert len(new)==len(old)==839
        assert {k:v for k,v in new.items() if not v.startswith("unconnected-")}==expected
        assert old==new
        assert all(f.GetAttributes() & pcb.FP_DNP for f in B.values())
        assert all(math.dist((v["gx"],v["gy"]),(v["x"]+35,v["y"]+80))<.00001 for v in data)
    assert len(data)==len(B)
    boxes={r:box(f) for r,f in B.items()}
    for item in data:
        r=item["ref"]
        assert math.dist(xy(B[r]),(item["x"]+offsets,item["y"]+offsets))<.00001,r
        assert item.get("side","F")==("B" if B[r].IsFlipped() else "F"),r
        if r not in moves:
            continue
        assert not any(a.GetConnectivity().GetConnectedTracks(p) for p in A[r].Pads())
        assert not any(b.GetConnectivity().GetConnectedTracks(p) for p in B[r].Pads())
        assert B[r].IsFlipped()==(name=="host") and not B[r].IsLocked()
        assert math.dist(xy(B[r]),at(moves[r]))<.000001
        assert all(not p.GetDrillSize().x for p in B[r].Pads())
        if name=="host":
            outline=q["base_outline"]
            for x,y in itertools.product(boxes[r][::2],boxes[r][1::2]):
                assert all((t[0]-s[0])*(y-75-s[1])-(t[1]-s[1])*(x-75-s[0])>=-1e-6
                           for s,t in zip(outline,outline[1:]+outline[:1])),r
    near=min((gap(boxes[r],boxes[s]),r,s) for r in moves for s in B
             if r!=s and (B[r].IsFlipped()==B[s].IsFlipped() or s.startswith("H")))
    assert near[0]>=.199999,near
    sums=defaultdict(list)
    for r,m in moves.items():
        v=distance(A,m),distance(B,m)
        assert all(abs(val-float(m[key]))<.00051 for val,key in zip(v,["before_mm","after_mm"])),r
        assert v[1]<v[0],r
        sums[m["group"]].append(v)
        sums["all"].append(v)
        if r.startswith("C") and m["group"] in ("CLKA","CLKB") and "100nF" in B[r].GetValue():
            sums["clock_100nF"].append(v)
        if r.startswith("C"):
            grounds=[min((math.dist(xy(p),xy(u)) for p in board[r].Pads() for u in board[m["target"]].Pads()
                          if "GND" in p.GetNetname() and p.GetNetname()==u.GetNetname()),default=None)
                     for board in (A,B)]
            if None not in grounds:
                sums["nearest_same_ground"].append(grounds)
    ha,hb=hpwl(A),hpwl(B)
    assert ha.keys()==hb.keys()
    detail=[dict(net=n,before_mm=ha[n],after_mm=hb[n],delta_mm=round(hb[n]-ha[n],6)) for n in sorted(ha)]
    export_table(ROOT/(name+"-hpwl.csv"),detail)
    drc=json.loads(read(ROOT/(name+"-drc.json")))
    assert len(drc["unconnected_items"])==(415 if name=="host" else 499)
    if name=="host":
        assert not drc["violations"]
    else:
        base=json.loads(read(Path(sys.argv[2])))
        assert drc["violations"]==base["violations"]
        assert all(v["type"]=="lib_footprint_mismatch" and v["severity"]=="warning" for v in drc["violations"])
    result=dict(input_sha256=sha(src),output_sha256=sha(dst),footprints=len(B),pads=len(c2),
        moved=len(moves),moved_only_native_xy=True,tracks_and_vias=len(list(b.GetTracks())),zones=0,
        nets=len(ha),assigned_pad_objects=sum(bool(p.GetNetCode()) for f in B.values() for p in f.Pads()),
        pad_connectivity_partitions_equal=True,unconnected=len(drc["unconnected_items"]),
        drc_violations=drc["violations"],min_moved_courtyard_gap_mm=[round(near[0],6),*near[1:]],
        all_net_hpwl_mm=[round(sum(q.values()),6) for q in (ha,hb)],
        increased_hpwl=[v for v in detail if v["delta_mm"]>0],
        paired_distances_mm={k:dict(count=len(v),before=round(sum(a for a,b in v),5),
            after=round(sum(b for a,b in v),5),max_before=round(max(a for a,b in v),5),
            max_after=round(max(b for a,b in v),5)) for k,v in sums.items()})
    if name=="dock":
        result.update(schematic_endpoints=len(new),assigned_logical_endpoints=len(expected),
                      min_moved_to_high_pad_box_gap_mm=high_screen(A,B,moves))
    else:
        assert len(sums["clock_100nF"])==18
    print(name,result["all_net_hpwl_mm"],result["min_moved_courtyard_gap_mm"],result["increased_hpwl"])
    return result

if __name__=="__main__":
    dump(ROOT/"validation.json",{name:audit(name,*pair) for name,pair in PAIRS.items()})
