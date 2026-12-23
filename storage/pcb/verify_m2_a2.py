"""Independent existing-copper, pad-bearing placement and DRC regression gate.
Usage: python verify_m2_a2.py BASE_PCB BASE_DRC_JSON A2_DRC_JSON
BASE is precisely 6d824c455651feb8e1434bbc972d72077ab58a20 M.2 A1.
"""
import collections,json,pathlib,sys
import pcbnew as p
R=pathlib.Path(__file__).resolve().parent
base,old_drc,new_drc=map(pathlib.Path,sys.argv[1:4])
old=p.LoadBoard(str(base));new=p.LoadBoard(str(R/'SM128-M2.kicad_pcb'))
def pt(x):return(int(x.x),int(x.y))
def tr(t):
 if t.Type()==p.PCB_VIA_T:return ('via',pt(t.GetPosition()),tuple(t.GetWidth(l) for l in [p.F_Cu,p.In1_Cu,p.In2_Cu,p.In3_Cu,p.In4_Cu,p.B_Cu]),t.GetDrillValue(),t.TopLayer(),t.BottomLayer(),t.GetNetname())
 return ('track',tuple(sorted((pt(t.GetStart()),pt(t.GetEnd())))),t.GetWidth(),t.GetLayer(),t.GetNetname())
def pad(a):return(a.GetNumber(),pt(a.GetPosition()),pt(a.GetSize()),pt(a.GetDrillSize()),a.GetShape(),a.GetAttribute(),a.GetNetname(),a.GetLayerSet().FmtBin())
def fs(b):return {f.GetReference():(pt(f.GetPosition()),f.GetOrientationDegrees(),f.GetValue(),sorted(map(pad,f.Pads()))) for f in b.GetFootprints()}
fo,fn=fs(old),fs(new);assert fo.keys()==fn.keys()
delta=[x for x in sorted(fo) if fo[x]!=fn[x]]
assert delta==['J10']
assert not fo['J10'][3] and len(fn['J10'][3])==80
assert new.FindFootprintByReference('J10').IsDNP()
a,c=collections.Counter(map(tr,old.GetTracks())),collections.Counter(map(tr,new.GetTracks()));assert a==c and sum(a.values())==195
def v_sig(i):return(i['type'],i['severity'],i['description'],tuple(sorted((j['description'],j['pos']['x'],j['pos']['y']) for j in i['items'])))
def drc(pth):
 x=json.loads(pth.read_text())
 return collections.Counter(map(v_sig,x['violations'])),len(x['unconnected_items'])
u,uc=drc(old_drc);v,vc=drc(new_drc);assert u==v and sum(v.values())==10 and uc==vc==0
assert set(k[0] for k in v)=={'copper_edge_clearance'}
# A0/ A1 copper fill areas are not equal: intentional exterior substrate trims.
zones=lambda b:[{'net':z.GetNetname(),'layer_id':z.GetLayer(),'layer':b.GetLayerName(z.GetLayer()),'area_mm2':z.GetFilledArea()/1e12} for z in b.Zones()]
z0,z1=zones(old),zones(new);assert len(z0)==len(z1)==1 and z0[0]['net']==z1[0]['net']=='GND'
assert z0[0]['layer_id']==z1[0]['layer_id']==p.In1_Cu and z1[0]['area_mm2']<z0[0]['area_mm2']
report={'baseline_commit':'6d824c455651feb8e1434bbc972d72077ab58a20','unchanged_copper_tracks_and_vias':sum(a.values()),
'pad_bearing_footprints_unchanged':sum(bool(i[3]) for i in fo.values()),'all_pad_objects_unchanged':sum(len(i[3]) for i in fo.values()),
'changed_footprints':delta,'new_unassigned_dnp_location_pads':80,'old_drc_violations':sum(u.values()),'new_drc_violations':sum(v.values()),'new_drc_after_diff':0,
'unconnected':vc,'ground_zone_old':z0,'ground_zone_new':z1}
print(json.dumps(report,sort_keys=True,indent=2))

# Publish actual PCB polygon and courtyard bounds, used by separate CAD proof.
def mm(q):return [round(p.ToMM(q.x)-75,6),round(p.ToMM(q.y)-75,6)]
def contour(b):
    z=p.SHAPE_POLY_SET();assert b.GetBoardPolygonOutlines(z,False)
    assert z.OutlineCount()==1 and z.HoleCount(0)==5
    def pts(c):return [mm(c.CPoint(i)) for i in range(c.PointCount())]
    return {'outer':pts(z.Outline(0)),'holes':[pts(z.Hole(0,i)) for i in range(z.HoleCount(0))]}
def bounds(b):
    result={}
    for f in b.GetFootprints():
        z=f.GetBoundingBox(False,False)
        result[f.GetReference()]=[round(p.ToMM(x)-75,6) for x in (z.GetLeft(),z.GetTop(),z.GetRight(),z.GetBottom())]
    return result
geo={'A1':contour(old),'A2':contour(new),'A2_footprint_bbox':bounds(new)}
print('actual outline vertices',len(geo['A2']['outer']),file=sys.stderr)
(R/'m2-a2-geometry.json').write_text(json.dumps(geo,sort_keys=True,indent=2)+'\n')
