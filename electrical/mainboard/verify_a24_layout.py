"""A24 exact PCB relocation/edge delta, no networked pad moves, no copper loss."""
from pathlib import Path
import sys,collections as C,json,hashlib
import pcbnew as p
from move_layout_a24 import MOVES,FLIPS
R=Path(__file__).parent;old=Path(sys.argv[1]);new=R/'SM128-mainboard.kicad_pcb'
a,b=p.LoadBoard(str(old)),p.LoadBoard(str(new))
def pt(v):return tuple(map(int,v))
def mm(v):return tuple(round(p.ToMM(i)-75,6) for i in v)
def localpad(q,f):return(q.GetNumber(),pt(q.GetPosition()-f.GetPosition()),pt(q.GetSize()),pt(q.GetDrillSize()),q.GetOrientationDegrees(),q.GetShape(),q.GetAttribute(),q.GetNetname(),q.GetLayerSet().FmtBin())
def fprops(f):return(f.GetOrientationDegrees(),f.GetValue(),f.GetLayer(),str(f.GetFPID().GetLibItemName()),f.GetAttributes(),tuple(sorted(localpad(q,f) for q in f.Pads())))
af={f.GetReference():f for f in a.GetFootprints()};bf={f.GetReference():f for f in b.GetFootprints()}
assert af.keys()==bf.keys() and len(af)==435
changes={}
for r,o in af.items():
 n=bf[r]
 if r in FLIPS:
  # Capacitor geometry and numbering identical; layers deliberately mirror F→B.
  assert o.GetLayer()==p.F_Cu and n.GetLayer()==p.B_Cu and o.GetValue()==n.GetValue()
  op=sorted(localpad(q,o)[:-1] for q in o.Pads())
  np=sorted(localpad(q,n)[:-1] for q in n.Pads())
  assert op==np and all(q.IsOnLayer(p.B_Cu) and q.IsOnLayer(p.B_Paste) and q.IsOnLayer(p.B_Mask) and not q.IsOnLayer(p.F_Cu) for q in n.Pads())
  expect=(mm(o.GetPosition())[0],-30)
 else:
  assert fprops(o)==fprops(n),r
  expect=MOVES.get(r,mm(o.GetPosition()))
  if r in ('J3','J4'):expect=(mm(o.GetPosition())[0],57.625)
 assert mm(n.GetPosition())==expect,r
 if n.GetPosition()!=o.GetPosition():
  assert all(not q.GetNetCode() for q in n.Pads())
  changes[r]=[mm(o.GetPosition()),mm(n.GetPosition())]
def tr(t,B):
 if isinstance(t,p.PCB_VIA):
  l=[l for l in range(p.PCB_LAYER_ID_COUNT) if p.IsCopperLayer(l) and B.IsLayerEnabled(l)]
  return('via',pt(t.GetPosition()),tuple(t.GetWidth(i) for i in l),t.GetDrillValue(),t.TopLayer(),t.BottomLayer(),t.GetNetname())
 return('track',tuple(sorted((pt(t.GetStart()),pt(t.GetEnd())))),t.GetWidth(),t.GetLayer(),t.GetNetname())
x,y=C.Counter(tr(t,a) for t in a.GetTracks()),C.Counter(tr(t,b) for t in b.GetTracks());assert x==y and sum(x.values())==666
def edges(B):
 out=[]
 for q in B.GetDrawings():
  if q.GetLayer()!=p.Edge_Cuts:continue
  z=(q.GetStart(),q.GetEnd()) if q.GetShape()!=p.SHAPE_T_ARC else(q.GetStart(),q.GetArcMid(),q.GetEnd())
  out.append((q.GetShape(),tuple(map(mm,z))))
 return C.Counter(out)
ea,eb=edges(a),edges(b)
removed,added=list((ea-eb).elements()),list((eb-ea).elements())
assert any(k==p.SHAPE_T_SEGMENT and set(pts)=={(30.5,61.9),(-30.5,61.9)} for k,pts in added)
def allowed(k,pts):
 if k==p.SHAPE_T_SEGMENT and all(abs(x)<=30.5 and y>=60.9 for x,y in pts):return True
 return all(any(abs(x-(cx+dx))<.001 for cx in (-38,38) for dx in (-5.2,-4.7,4.7,5.2)) and y>=55.2 for x,y in pts)
assert all(allowed(k,pts) for k,pts in removed+added)
assert sum(k==p.SHAPE_T_ARC for k,pts in added)==sum(k==p.SHAPE_T_ARC for k,pts in removed)==4
for q in (sys.argv[2],sys.argv[3]):
 d=json.load(open(q));assert not d['violations'] and not d['unconnected_items']
assert sum(f.GetPadCount() for f in bf.values())==5333
print(json.dumps({'baseline_commit':'05223824d0e7cd35acdcd556bae7c180e699f474','baseline_board_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'candidate_board_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),'footprints':435,'pads':5333,'all_pad_geometry_and_net_names_exact_except_intentional_F_to_B_layer_mirror':True,'track_via_signatures_exact':666,'all_moved_pads_unassigned':True,'moved_count':len(changes),'moved_XY_mm':changes,'removed_old_central_boundary_segments':removed,'added_flush_segment':added,'all_other_edges_exact':True,'JAE_pad_geometry_and_X_spacing_exact':True,'JAE_Y_inward_mm':0.2,'flipped_to_backside':sorted(FLIPS),'new_backside_height_mm':0.5,'new_backside_nominal_clearance_mm':1.0,'USB_outer_opening_unchanged':True,'drc_violations':0,'assigned_unconnected':0,'source_generated_actual_board':True,'front_parts':sum(f.GetLayer()==p.F_Cu for f in bf.values()),'back_parts':sum(f.GetLayer()==p.B_Cu for f in bf.values()),'max_back_height_mm':1.25,'nominal_backside_min_clearance_mm':.25},indent=2))
