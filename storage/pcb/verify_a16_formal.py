"""Formal-main -> A16 functional pad/net and intentional layout/copper changes.
A15 changed socket lands and eFuse routing; therefore do not assert old copper exact."""
import collections as C,hashlib,json,sys
from pathlib import Path
import pcbnew as p
R=Path(__file__).resolve().parent
old=Path(sys.argv[1]);new=R/'SM128-M2.kicad_pcb';o=p.LoadBoard(str(old));n=p.LoadBoard(str(new))
of={f.GetReference():f for f in o.GetFootprints()};nf={f.GetReference():f for f in n.GetFootprints()}
assert set(of)-set(nf)=={'H1','H2','H3','H4'} and set(nf)-set(of)=={'J12','J13'}
for ref,f in nf.items():
 if ref in ('J10','J12','J13','L1'):
  assert all(not q.GetNetname() and not q.IsOnLayer(p.F_Paste) for q in f.Pads())
  assert f.GetAttributes() & p.FP_DNP
 else:
  assert C.Counter((q.GetNumber(),q.GetNetname()) for q in of[ref].Pads())==C.Counter((q.GetNumber(),q.GetNetname()) for q in f.Pads()),ref
assert all(f.GetLayer()==p.F_Cu for f in nf.values())
dr0=json.load(open(sys.argv[2]));dr1=json.load(open(sys.argv[3]))
assert len(dr0['violations'])==8 and not dr1['violations'] and not dr1['unconnected_items']
def mm(v):return tuple(round(p.ToMM(i)-75,6) for i in v)
def tr(t,T):
 if isinstance(t,p.PCB_VIA):return ('via',T(mm(t.GetPosition())),tuple(t.GetWidth(l) for l in (p.F_Cu,p.In1_Cu,p.In2_Cu,p.In3_Cu,p.In4_Cu,p.B_Cu)),t.GetDrillValue(),t.TopLayer(),t.BottomLayer(),t.GetNetname())
 return ('track',tuple(sorted((T(mm(t.GetStart())),T(mm(t.GetEnd()))))),t.GetWidth(),t.GetLayer(),t.GetNetname())
xs=(-36.75,-12.25,12.25,36.75);ys=(-37.5,-12.5,12.5,37.5)
def slot(q,i):return(round(xs[i]+ys[i]-q[1],6),round(q[0]+20.8,6))
def move(q):return(round(q[0]-10,6),round(q[1]+9.8,6))
def transform(q):return slot(q,min(range(4),key=lambda i:abs(q[1]-ys[i]))) if q[0]<-45 else move(q)
a,b=C.Counter(tr(t,transform) for t in o.GetTracks()),C.Counter(tr(t,lambda q:q) for t in n.GetTracks())
print(json.dumps({'baseline_commit':'8304d20a8f7af6911a0db863a51130c57e7d4b0b','baseline_PCB_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'candidate_PCB_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),'retained_pin_number_and_assigned_net_sets_exact':True,'back_footprints':0,'formal_to_A16_old_DRCS':8,'new_DRC_violations':0,'assigned_unconnected':0,'old_copper_objects':sum(a.values()),'old_copper_objects_exact_after_A14_transform':sum((a&b).values()),'new_copper_objects_total':sum(b.values()),'local_SMT_and_eFuse_reworked_intentionally':True,'removed_H1_H2_H3_H4':True,'new_60pin_BTB_alt_DNP':True,'new_L1_real_footprint_DNP':True},indent=2))
