"""Compare actual baseline and regenerated CE candidate without relaxing existing DRC."""
import collections as c, json, math, pathlib, sys, pcbnew as p
root=pathlib.Path(__file__).resolve().parent
old=p.LoadBoard(sys.argv[1]);new=p.LoadBoard(sys.argv[2] if len(sys.argv)>2 else str(root/'SM128-mainboard.kicad_pcb'))
def pt(q):return int(q.x),int(q.y)
layers=[p.F_Cu,p.B_Cu,p.In1_Cu,p.In2_Cu,p.In3_Cu,p.In4_Cu,p.In5_Cu,p.In6_Cu,p.In7_Cu,p.In8_Cu]
def tr(t):
    if isinstance(t,p.PCB_VIA):return ('via',t.GetNetname(),pt(t.GetPosition()),tuple(t.GetWidth(l) for l in layers),t.GetDrillValue(),t.TopLayer(),t.BottomLayer())
    return ('track',t.GetNetname(),t.GetLayer(),t.GetWidth(),tuple(sorted([pt(t.GetStart()),pt(t.GetEnd())])))
def tracks(b):return c.Counter(map(tr,b.GetTracks()))
def contour(x):return tuple(sorted(pt(x.CPoint(i)) for i in range(x.PointCount())))
def poly(s):return tuple(sorted((contour(s.COutline(i)),tuple(sorted(contour(s.CHole(i,j)) for j in range(s.HoleCount(i))))) for i in range(s.OutlineCount())))
def zones(b):return {z.GetNetname():(z.GetLayer(),poly(z.Outline()),poly(z.GetFilledPolysList(z.GetLayer())),z.GetFilledPolysList(z.GetLayer()).Area()) for z in b.Zones()}
def pad(z):
    # Shape, outline and solder windows preserved; explicit attributes checked separately.
    return z.GetNumber(),z.GetNetname(),pt(z.GetPosition()),pt(z.GetSize()),pt(z.GetDrillSize()),z.GetShape(),z.GetLayerSet().FmtHex()
def feet(b):return {f.GetReference():(f.GetValue(),str(f.GetFPID().GetLibItemName()),pt(f.GetPosition()),f.GetOrientationDegrees(),f.GetLayer(),f.GetAttributes(),tuple(sorted(map(pad,f.Pads())))) for f in b.GetFootprints()}
def edge(d):
    v=[d.GetShape(),d.GetLayer(),pt(d.GetStart()),pt(d.GetEnd()),d.GetWidth()]
    if d.GetShape()==p.SHAPE_T_ARC:v.append(pt(d.GetArcMid()))
    return tuple(v)
def edges(b):return c.Counter(edge(d) for d in b.GetDrawings() if d.GetLayer()==p.Edge_Cuts)
a,b=tracks(old),tracks(new);removed=a-b;added=b-a
assert sum(a.values())==621 and sum(removed.values())==4
def at(x,y):return round(x*1e6),round(y*1e6)
old_ts=[(p.F_Cu,[(26,90.8),(26,90.2),(25.7,89.9)]),(p.B_Cu,[(25.7,89.9),(26.09,89.7)])]
expected=c.Counter(('track','CHG_TS',l,200000,tuple(sorted((at(*u),at(*v))))) for l,pts in old_ts for u,v in zip(pts,pts[1:]))
expected[('via','CHG_TS',at(25.7,89.9),(600000,)*10,300000,p.F_Cu,p.B_Cu)]=1
assert removed==expected,(removed,expected)
assert sum(added.values())==49 and {x[1] for x in added}=={'CHG_TS','CHG_CE_N','CHG_CE_REQ','CHG_PGND','AON_3V3','AON_GND'}
zo,zn=zones(old),zones(new)
assert zo.keys()==zn.keys()
assert zo['GND']==zn['GND'] and all(zo[n][:2]==zn[n][:2] for n in zo)
assert edges(old)==edges(new) and sum(edges(old).values())==129
fo,fn=feet(old),feet(new)
changed=sorted(k for k in fo if fo[k]!=fn[k]);newrefs=sorted(fn.keys()-fo.keys())
assert changed==['Q42','R310','R311','U5'],changed
assert newrefs==['R455'],newrefs
assert len(fn)==434 and sum(len(f[-1])for f in fn.values())==5213
assert fn['R455'][5]&p.FP_DNP
pads={(f.GetReference(),z.GetNumber()):z.GetNetname()for f in new.GetFootprints()for z in f.Pads()if z.GetNumber()}
assert {k for k,v in pads.items() if v=='CHG_CE_REQ'}=={('Q42','1'),('R311','1')}
assert {k for k,v in pads.items() if v=='CHG_CE_N'}=={('U5','7'),('R310','2'),('Q42','3')}
assert pads['R455','1']=='CHG_PGND' and pads['R455','2']=='AON_GND'
assert not any(v for (r,k),v in pads.items() if r in ('J1','J2','J3','J4','J5','J6','U40','Q41','F1','D3','U47'))
assert not pads['D1','2'] and not pads['D2','2']
for n in ('CHG_ACN','CHG_ACP','CHG_SRN','CHG_SRP','CHG_SW1','CHG_SW2','CHG_HIDRV1','CHG_HIDRV2','CHG_LODRV1','CHG_LODRV2'):
    assert c.Counter({k:v for k,v in a.items()if k[1]==n})==c.Counter({k:v for k,v in b.items()if k[1]==n})
pv=[(f.GetReference(),z)for f in new.GetFootprints()for z in f.Pads()if z.IsOnLayer(p.F_Cu)or z.IsOnLayer(p.B_Cu)]
dists=[];nvia=0
for v in new.GetTracks():
    if not isinstance(v,p.PCB_VIA) or tr(v) not in added:continue
    nvia+=1;x,y=map(p.ToMM,v.GetPosition());rad=p.ToMM(v.GetWidth(p.F_Cu))/2
    assert v.GetDrillValue()==p.FromMM(.30) and v.GetWidth(p.F_Cu)==p.FromMM(.55)
    for r,z in pv:
        bb=z.GetBoundingBox();xa,ya=map(p.ToMM,bb.GetOrigin());w,h=map(p.ToMM,bb.GetSize())
        dd=math.hypot(max(xa-x,0,x-xa-w),max(ya-y,0,y-ya-h))-rad
        dists.append((dd,r,z.GetNumber(),(x,y)))
assert nvia==6 and min(dists)[0]>=.05,min(dists)
print(json.dumps({'base':'2426a20fecc03c4fea747f53b6c90c01eef7ee1f','old_all_tracks_exact':sum((a&b).values()),'removed_TS_tracks':3,'removed_TS_via':1,'new_tracks':sum(added.values())-nvia,'new_vias':nvia,'new_via_to_face_pad_bbox_min_gap_mm':round(min(dists)[0],5),'new_via_nearest':min(dists)[1:],'prior_zone_geometry_exact':['GND'],'AON_GND_filled_mm2_before':zo['AON_GND'][3]/1e12,'AON_GND_filled_mm2_after':zn['AON_GND'][3]/1e12,'CHG_PGND_filled_mm2_before':zo['CHG_PGND'][3]/1e12,'CHG_PGND_filled_mm2_after':zn['CHG_PGND'][3]/1e12,'edge_objects_exact':sum(edges(old).values()),'changed_refs':changed,'new_refs':newrefs,'total_footprints':len(fn),'total_pads':sum(len(f[-1]) for f in fn.values()),'total_copper':sum(b.values()),'external_source_return_connected':False,'ce_permit_connected':False,'reference_jumper_default_dnp':True},indent=2,sort_keys=True))
