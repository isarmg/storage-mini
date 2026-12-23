"""Independent readback of the new AON latch (not a functional safety test).
Usage: /usr/bin/python3 verify_latch_revision.py BASE_PCB [NEW_PCB]
"""
import collections as c,json,math,pathlib,sys,pcbnew as p
root=pathlib.Path(__file__).resolve().parent
old=p.LoadBoard(sys.argv[1]);new=p.LoadBoard(sys.argv[2] if len(sys.argv)>2 else str(root/'SM128-mainboard.kicad_pcb'))
def pt(x):return int(x.x),int(x.y)
layers=[p.F_Cu,p.B_Cu,p.In1_Cu,p.In2_Cu,p.In3_Cu,p.In4_Cu,p.In5_Cu,p.In6_Cu,p.In7_Cu,p.In8_Cu]
def tr(t):
 if isinstance(t,p.PCB_VIA):return ('via',t.GetNetname(),pt(t.GetPosition()),tuple(t.GetWidth(l) for l in layers),t.GetDrillValue(),t.TopLayer(),t.BottomLayer())
 return ('track',t.GetNetname(),t.GetLayer(),t.GetWidth(),tuple(sorted([pt(t.GetStart()),pt(t.GetEnd())])))
def tracks(b):return c.Counter(map(tr,b.GetTracks()))
def contour(x):return tuple(sorted(pt(x.CPoint(i)) for i in range(x.PointCount())))
def poly(s):return tuple(sorted((contour(s.COutline(i)),tuple(sorted(contour(s.CHole(i,j)) for j in range(s.HoleCount(i))))) for i in range(s.OutlineCount())))
def zones(b):return {z.GetNetname():(z.GetLayer(),poly(z.Outline()),poly(z.GetFilledPolysList(z.GetLayer())),z.GetFilledPolysList(z.GetLayer()).Area()) for z in b.Zones()}
def pad(z):return z.GetNumber(),z.GetNetname(),pt(z.GetPosition()),pt(z.GetSize()),pt(z.GetDrillSize()),z.GetShape(),z.GetLayerSet().FmtHex()
def feet(b):return {f.GetReference():(f.GetValue(),str(f.GetFPID().GetLibItemName()),pt(f.GetPosition()),f.GetOrientationDegrees(),f.GetLayer(),tuple(sorted(map(pad,f.Pads())))) for f in b.GetFootprints()}
def edge(d):
 e=[d.GetShape(),d.GetLayer(),pt(d.GetStart()),pt(d.GetEnd()),d.GetWidth()]
 if d.GetShape()==p.SHAPE_T_ARC:e.append(pt(d.GetArcMid()))
 return tuple(e)
def edges(b):return c.Counter(edge(d) for d in b.GetDrawings() if d.GetLayer()==p.Edge_Cuts)
a,z=tracks(old),tracks(new)
assert not a-z and sum(a.values())==514
added=z-a
assert sum(added.values())==107 and {x[1] for x in added}=={'AON_3V3','AON_GND','AON_PGOOD','AON_RESET_RAW','AON_RESET_N','AON_ARM_REQ','AON_ARM_CLK','AON_ARMED'}
zo,zn=zones(old),zones(new)
assert zo.keys()==zn.keys()
assert all(zo[n]==zn[n] for n in zo if n!='AON_GND') and zo['AON_GND'][:2]==zn['AON_GND'][:2]
assert edges(old)==edges(new) and sum(edges(old).values())==129
fo,fn=feet(old),feet(new)
changed=sorted(k for k in fo if fo[k]!=fn[k]);addrefs=sorted(fn.keys()-fo.keys())
assert changed==['C400','C402','R312','R313','U41','U43'],changed
assert addrefs==['C453','R454','U55'],addrefs
assert len(fn)==433 and sum(len(f[-1]) for f in fn.values())==5211
# independent land geometry from exact producer board layout drawings
ref={f.GetReference():f for f in new.GetFootprints()}
def land(r,n,l):
 f=ref[r]
 return {tuple(round(p.ToMM(v),5) for v in (*tuple(z.GetPosition()-f.GetPosition()),*z.GetSize())) for z in f.Pads() if z.GetNumber()==n and z.IsOnLayer(l)}
for r,span,pitch,a0,b0 in [('U41',.975,.65,.45,.30),('U55',1.1,.65,.90,.40)]:
 for i in range(3):
  assert land(r,str(i+1),p.B_Cu)=={(-span,(1-i)*pitch,a0,b0)}
  assert land(r,str(6-i),p.B_Cu)=={(span,(1-i)*pitch,a0,b0)}
assert land('U41','7',p.B_Cu)=={(0.,0.,1.,1.6)}
assert land('U41','',p.B_Paste)=={(0.,-.45,1.,.7),(0.,.45,1.,.7)}
# All new through holes are outside both face pad rectangles (conservative).
# We do not infer manufacturing tolerances or insulation compliance.
pv=[(f.GetReference(),pad0) for f in new.GetFootprints() for pad0 in f.Pads() if pad0.IsOnLayer(p.F_Cu) or pad0.IsOnLayer(p.B_Cu)]
dists=[];nvia=0
for t in new.GetTracks():
 if not isinstance(t,p.PCB_VIA) or tr(t) not in added:continue
 nvia+=1;x,y=map(p.ToMM,t.GetPosition());rad=p.ToMM(t.GetWidth(p.F_Cu))/2
 assert t.GetDrillValue()==p.FromMM(.30) and t.GetWidth(p.F_Cu)==p.FromMM(.55)
 for r,pad0 in pv:
  bb=pad0.GetBoundingBox();xa,ya=map(p.ToMM,bb.GetOrigin());w,h=map(p.ToMM,bb.GetSize())
  d=math.hypot(max(xa-x,0,x-xa-w),max(ya-y,0,y-ya-h))-rad
  dists.append((d,r,pad0.GetNumber(),(x,y)))
assert nvia==14 and min(dists)[0]>=.06,min(dists)
print(json.dumps({'base':'6d824c455651feb8e1434bbc972d72077ab58a20','old_all_tracks_exact':sum(a.values()),'new_tracks':sum(added.values())-nvia,'new_vias':nvia,'new_via_to_face_pad_bbox_min_gap_mm':round(min(dists)[0],5),'new_via_nearest':min(dists)[1:],'prior_zone_geometry_exact':sorted(set(zo)-{'AON_GND'}),'aon_filled_mm2_before':zo['AON_GND'][3]/1e12,'aon_filled_mm2_after':zn['AON_GND'][3]/1e12,'edge_objects_exact':sum(edges(old).values()),'changed_refs':changed,'new_refs':addrefs,'total_footprints':len(fn),'total_pads':sum(len(f[-1]) for f in fn.values())},indent=2,sort_keys=True))
