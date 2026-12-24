"""Independent host-only delta: J1/J2 remain exact; only J8 is added.
Usage: /usr/bin/python3 verify_btb120_host.py OLD_BOARD OLD_DRC NEW_DRC
"""
import collections as C,hashlib,json,sys
from pathlib import Path
import pcbnew as p
R=Path(__file__).resolve().parent;old=Path(sys.argv[1]);new=R/'SM128-mainboard.kicad_pcb'
o,n=p.LoadBoard(str(old)),p.LoadBoard(str(new))
def pt(v):return tuple(map(int,v))
def pad(q):return (q.GetNumber(),pt(q.GetPosition()),pt(q.GetSize()),pt(q.GetDrillSize()),q.GetOrientationDegrees(),q.GetShape(),q.GetAttribute(),q.GetNetname(),q.GetLayerSet().FmtBin())
def fp(b):
    return {f.GetReference():(pt(f.GetPosition()),f.GetOrientationDegrees(),f.GetValue(),f.GetLayer(),str(f.GetFPID().GetLibItemName()),f.GetAttributes(),tuple(sorted(map(pad,f.Pads())))) for f in b.GetFootprints()}
a,b=fp(o),fp(n)
assert len(a)==434 and len(b)==435 and b.keys()-a.keys()=={'J8'} and all(a[k]==b[k] for k in a)
assert sum(len(f[-1]) for f in a.values())==5213 and sum(len(f[-1]) for f in b.values())==5333
def tr(t,B):
    if isinstance(t,p.PCB_VIA):
        l=[l for l in range(p.PCB_LAYER_ID_COUNT) if p.IsCopperLayer(l) and B.IsLayerEnabled(l)]
        return ('via',pt(t.GetPosition()),tuple(t.GetWidth(i) for i in l),t.GetDrillValue(),t.TopLayer(),t.BottomLayer(),t.GetNetname())
    return ('track',tuple(sorted((pt(t.GetStart()),pt(t.GetEnd())))),t.GetWidth(),t.GetLayer(),t.GetNetname())
x,y=C.Counter(tr(t,o) for t in o.GetTracks()),C.Counter(tr(t,n) for t in n.GetTracks())
assert x==y and sum(x.values())==666
def edges(B):
    out=[]
    for q in B.GetDrawings():
        if q.GetLayer()!=p.Edge_Cuts:continue
        z=(q.GetStart(),q.GetEnd()) if q.GetShape()!=p.SHAPE_T_ARC else (q.GetStart(),q.GetArcMid(),q.GetEnd())
        out.append((q.GetShape(),tuple(map(pt,z))))
    return C.Counter(out)
assert edges(o)==edges(n)
def drc(q):
    j=json.load(open(q));return len(j['violations']),len(j['unconnected_items'])
assert drc(sys.argv[2])==drc(sys.argv[3])==(0,0)
coords={}
for ref,expected in [('J1',(-28,-46)),('J2',(28,-46)),('J8',(0,-46))]:
    f=n.FindFootprintByReference(ref);v=tuple(round(p.ToMM(i)-75,6) for i in f.GetPosition())
    assert v==expected and f.GetOrientationDegrees()==0 and f.GetPadCount()==120 and all(q.GetNetCode()==0 for q in f.Pads())
    r=f.GetBoundingBox(False,False);bb=[round(p.ToMM(i)-75,6) for i in (r.GetLeft(),r.GetTop(),r.GetRight(),r.GetBottom())]
    coords[ref]={'center_mm':v,'bbox_mm':bb,'pads':120,'orientation_deg':0,'DNP':bool(f.GetAttributes()&p.FP_DNP),'F_Paste_pad_count':sum(q.IsOnLayer(p.F_Paste) for q in f.Pads())}
assert coords['J8']['DNP'] and not coords['J1']['DNP'] and not coords['J2']['DNP']
assert all(v['F_Paste_pad_count']==120 for v in coords.values())
print(json.dumps({'baseline_commit':'939df4a94aff1c051cf124a4ce0d4034dbcc881a','baseline_board_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'candidate_board_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),'all_434_original_footprints_and_5213_pad_objects_unchanged':True,'old_666_tracks_vias_unchanged':True,'native_edges_exact':True,'new_footprint':'J8','total_footprints':435,'pad_objects':5333,'drc':0,'assigned_unconnected':0,'connectors':coords,'root_port_pinout_or_full_FPC_qualified':False},indent=2,sort_keys=True))
