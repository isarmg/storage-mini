"""Verify AON candidate against the exact e838bf1 (2f8f690 electrical) baseline.
Independent physical-copper, footprint and outline regression, not electrical sign-off.
Usage: python verify_aon_revision.py BASE_PCB [CANDIDATE_PCB]
"""
import collections,json,pathlib,sys
import pcbnew as p
R=pathlib.Path(__file__).resolve().parent
old=p.LoadBoard(sys.argv[1]);new=p.LoadBoard(sys.argv[2] if len(sys.argv)>2 else str(R/'SM128-mainboard.kicad_pcb'))
def pt(x):return int(x.x),int(x.y)
def tr(t):
 if isinstance(t,p.PCB_VIA):return ('via',pt(t.GetPosition()),tuple(t.GetWidth(l) for l in [p.F_Cu,p.In1_Cu,p.In2_Cu,p.In3_Cu,p.In4_Cu,p.In5_Cu,p.In6_Cu,p.In7_Cu,p.In8_Cu,p.In9_Cu,p.In10_Cu,p.B_Cu]),t.GetDrillValue(),t.TopLayer(),t.BottomLayer(),t.GetNetname())
 return ('track',t.GetNetname(),t.GetLayer(),t.GetWidth(),tuple(sorted([pt(t.GetStart()),pt(t.GetEnd())])))
def tracks(b,exclude=True):return collections.Counter(tr(t) for t in b.GetTracks() if not exclude or not t.GetNetname().startswith('AON_'))
def contour(x):return tuple(sorted(pt(x.CPoint(i)) for i in range(x.PointCount())))
def poly(s):return tuple(sorted((contour(s.COutline(i)),tuple(sorted(contour(s.CHole(i,j)) for j in range(s.HoleCount(i))))) for i in range(s.OutlineCount())))
def zones(b):return {z.GetNetname():(z.GetLayer(),poly(z.Outline()),poly(z.GetFilledPolysList(z.GetLayer())),z.GetFilledPolysList(z.GetLayer()).Area()) for z in b.Zones() if not z.GetNetname().startswith('AON_')}
def pads(f):return tuple(sorted((a.GetNumber(),a.GetNetname(),pt(a.GetPosition()),pt(a.GetSize()),pt(a.GetDrillSize()),a.GetShape(),a.GetLayerSet().FmtHex()) for a in f.Pads()))
def feet(b):return {f.GetReference():(f.GetValue(),str(f.GetFPID().GetLibItemName()),pt(f.GetPosition()),f.GetOrientationDegrees(),f.GetLayer(),pads(f)) for f in b.GetFootprints()}
def edge(d):
 e=[d.GetShape(),d.GetLayer(),pt(d.GetStart()),pt(d.GetEnd()),d.GetWidth()]
 if d.GetShape()==p.SHAPE_T_ARC:e.append(pt(d.GetArcMid()))
 return tuple(e)
def edges(b):return collections.Counter(edge(d) for d in b.GetDrawings() if d.GetLayer()==p.Edge_Cuts)
a,c=tracks(old),tracks(new);assert a==c and sum(a.values())==427
assert zones(old)==zones(new)
assert edges(old)==edges(new) and sum(edges(old).values())==129
fo,fn=feet(old),feet(new);assert fo.keys()<=fn.keys()
changed=sorted(k for k in fo if fo[k]!=fn[k]);newrefs=sorted(set(fn)-set(fo))
assert newrefs==['R453']
assert all(all(not z[1] for z in fo[r][-1]) for r in changed if not any(z[1].startswith('AON_') for z in fo[r][-1]))
copper=tracks(new,False);assert sum(copper.values())==514
assert len(fn)==430 and sum(len(f[-1]) for f in fn.values())==5198
print(json.dumps({'baseline_commit':'e838bf1aed9619030f721feea04ad21b0397cde1','non_aon_exact_copper_objects':sum(a.values()),'old_zones_exact':sorted(zones(old)),'board_edges_exact':sum(edges(old).values()),'changed_old_refs':changed,'added_refs':newrefs,'total_copper_objects':sum(copper.values()),'total_footprints':len(fn),'total_pads':sum(len(f[-1]) for f in fn.values())},sort_keys=True,indent=2))
