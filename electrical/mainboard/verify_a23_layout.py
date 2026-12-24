"""Exact two-board regression for relocation-only A23. Usage OLD_PCB OLD_DRC NEW_DRC."""
from pathlib import Path
import sys,collections as C,json,hashlib
import pcbnew as p
from move_layout_a23 import offset
R=Path(__file__).parent;old=Path(sys.argv[1]);new=R/'SM128-mainboard.kicad_pcb'
a,b=p.LoadBoard(str(old)),p.LoadBoard(str(new))
meta=json.load(open(R/'placement.json'))
def pt(v):return tuple(map(int,v))
def localpad(q,f):return(q.GetNumber(),pt(q.GetPosition()-f.GetPosition()),pt(q.GetSize()),pt(q.GetDrillSize()),q.GetOrientationDegrees(),q.GetShape(),q.GetAttribute(),q.GetNetname(),q.GetLayerSet().FmtBin())
def fprops(f):return(f.GetOrientationDegrees(),f.GetValue(),f.GetLayer(),str(f.GetFPID().GetLibItemName()),f.GetAttributes(),tuple(sorted(localpad(q,f) for q in f.Pads())))
af={f.GetReference():f for f in a.GetFootprints()};bf={f.GetReference():f for f in b.GetFootprints()}
assert af.keys()==bf.keys() and len(af)==435
changes={}
for item in meta['components']:
 r=item['ref'];o,n=af[r],bf[r]
 assert fprops(o)==fprops(n),r
 delta=pt(n.GetPosition()-o.GetPosition());assert delta==(0,p.FromMM(offset(item))),r
 if delta!=(0,0):
  assert all(not q.GetNetCode() for q in n.Pads())
  changes[r]=[round(p.ToMM(o.GetPosition().y)-75,6),round(p.ToMM(n.GetPosition().y)-75,6)]
def tr(t,B):
 if isinstance(t,p.PCB_VIA):
  l=[l for l in range(p.PCB_LAYER_ID_COUNT) if p.IsCopperLayer(l) and B.IsLayerEnabled(l)]
  return('via',pt(t.GetPosition()),tuple(t.GetWidth(i) for i in l),t.GetDrillValue(),t.TopLayer(),t.BottomLayer(),t.GetNetname())
 return('track',tuple(sorted((pt(t.GetStart()),pt(t.GetEnd())))),t.GetWidth(),t.GetLayer(),t.GetNetname())
x,y=C.Counter(tr(t,a) for t in a.GetTracks()),C.Counter(tr(t,b) for t in b.GetTracks())
assert x==y and sum(x.values())==666
def edges(B):
 out=[]
 for q in B.GetDrawings():
  if q.GetLayer()!=p.Edge_Cuts:continue
  z=(q.GetStart(),q.GetEnd()) if q.GetShape()!=p.SHAPE_T_ARC else(q.GetStart(),q.GetArcMid(),q.GetEnd())
  out.append((q.GetShape(),tuple(map(pt,z))))
 return C.Counter(out)
assert edges(a)==edges(b)
for q in (sys.argv[2],sys.argv[3]):
 d=json.load(open(q));assert not d['violations'] and not d['unconnected_items']
assert sum(f.GetPadCount() for f in bf.values())==5333
print(json.dumps({'baseline_commit':'b8c84076cb1fdc8d44dec35aeb2606141cfb262c','baseline_board_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'candidate_board_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),'footprints':435,'pads':5333,'all_pad_local_signatures_and_net_names_exact':True,'track_via_signatures_exact':666,'outline_exact':True,'all_moved_pads_unassigned':True,'moved_count':len(changes),'moved_Y_mm':changes,'drc_violations':0,'assigned_unconnected':0},indent=2))
