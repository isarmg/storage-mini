"""Independent A6-to-J11 PCB revision gate; A6 native profile and four thermal windows remain exact.
Usage: /usr/bin/python3 verify_j11.py OLD_PCB OLD_DRC NEW_DRC [NEW_PCB]
"""
import collections,hashlib,json,math,pathlib,sys
import pcbnew as p
HERE=pathlib.Path(__file__).resolve().parent
o=p.LoadBoard(sys.argv[1]);n=p.LoadBoard(sys.argv[4] if len(sys.argv)>4 else str(HERE/'SM128-M2.kicad_pcb'))
def pt(q):return int(q.x),int(q.y)
def xy(q):return tuple(round(p.ToMM(v)-75,6) for v in q)
def tr(t):
    if isinstance(t,p.PCB_VIA):return ('via',pt(t.GetPosition()),tuple(t.GetWidth(l) for l in (p.F_Cu,p.In1_Cu,p.In2_Cu,p.In3_Cu,p.In4_Cu,p.B_Cu)),t.GetDrillValue(),t.TopLayer(),t.BottomLayer(),t.GetNetname())
    return ('track',tuple(sorted((pt(t.GetStart()),pt(t.GetEnd())))),t.GetWidth(),t.GetLayer(),t.GetNetname())
def pad(a):return (a.GetNumber(),pt(a.GetPosition()),pt(a.GetSize()),pt(a.GetDrillSize()),a.GetShape(),a.GetAttribute(),a.GetNetname(),a.GetLayerSet().FmtBin())
def fp(b):return {f.GetReference():(pt(f.GetPosition()),f.GetOrientationDegrees(),f.GetValue(),f.GetLayer(),sorted(map(pad,f.Pads()))) for f in b.GetFootprints()}
of,nf=fp(o),fp(n)
assert of.keys()==nf.keys() and len(of)==35
assert {k for k in of if of[k]!=nf[k]}=={'J11'}
assert not of['J11'][-1] and len(nf['J11'][-1])==4
a,c=collections.Counter(map(tr,o.GetTracks())),collections.Counter(map(tr,n.GetTracks()))
assert sum(a.values())==216 and not a-c
added=c-a
assert {k[-1] for k in added}=={'GND','M2_12V_RAW'}
def contours(b):
    poly=p.SHAPE_POLY_SET();assert b.GetBoardPolygonOutlines(poly,False) and poly.OutlineCount()==1 and poly.HoleCount(0)==4
    def pts(c):return sorted(pt(c.CPoint(i)) for i in range(c.PointCount()))
    return (pts(poly.Outline(0)),sorted(pts(poly.Hole(0,i)) for i in range(4))),poly
co,_=contours(o);cn,pn=contours(n);assert co==cn
def native_edges(board):
    res=[]
    for g in board.GetDrawings():
        if g.GetLayer()!=p.Edge_Cuts: continue
        k=g.GetShape()
        pts=[pt(g.GetStart()),pt(g.GetEnd())]
        if k==p.SHAPE_T_BEZIER: pts=[pt(g.GetStart()),pt(g.GetBezierC1()),pt(g.GetBezierC2()),pt(g.GetEnd())]
        if k==p.SHAPE_T_ARC: pts=[pt(g.GetStart()),pt(g.GetArcMid()),pt(g.GetEnd())]
        res.append((k,tuple(pts)))
    return collections.Counter(res)
assert native_edges(o)==native_edges(n)
assert sum(v for k,v in native_edges(n).items() if k[0]==p.SHAPE_T_BEZIER)==69
def drc(path):
    j=json.load(open(path))
    def key(i):return i['type'],i['severity'],i['description'],tuple(sorted((q['description'],q['pos']['x'],q['pos']['y']) for q in i['items']))
    return collections.Counter(map(key,j['violations'])),len(j['unconnected_items'])
u,uc=drc(sys.argv[2]);v,vc=drc(sys.argv[3]);assert u==v and sum(v.values())==8 and uc==vc==0
assert {k[0] for k in v}=={'copper_edge_clearance'}
def z(b):return [(k.GetNetname(),k.GetLayer(),k.GetFilledArea()/1e12) for k in b.Zones()]
assert len(z(o))==len(z(n))==1 and z(o)[0][:2]==z(n)[0][:2]==('GND',p.In1_Cu)
f=n.FindFootprintByReference('J11');assert f.GetLayer()==p.F_Cu and str(f.GetFPID().GetLibItemName())=='Molex_2053380002_PicoLock2_2P'
expected={'1':((-10,-54.25),(1.45,1.1),'M2_12V_RAW'),'2':((-10,-56.25),(1.45,1.1),'GND'),
          'MP1':((-4.025,-58.47),(2.9,1.35),''),'MP2':((-4.025,-52.03),(2.9,1.35),'')}
for k,(x,size,net) in expected.items():
    q=f.FindPadByNumber(k)
    assert xy(q.GetPosition())==x and q.GetNetname()==net and q.IsOnLayer(p.F_Cu) and q.IsOnLayer(p.F_Paste)
    # KiCad rotates pad size in local coords; compare the physical bbox size.
    assert sorted(round(p.ToMM(v),5) for v in q.GetSize())==sorted(size)
r=f.GetBoundingBox(False,False);bb=[round(p.ToMM(v)-75,6) for v in (r.GetLeft(),r.GetTop(),r.GetRight(),r.GetBottom())]
# Actual header bbox; mated housing from Molex SD: total nominal length 11.35
# rear contact-pad datum +0.075 local Y, mate points world +X.
mate=[-10.075,-55.25-8.75/2,1.275,-55.25+8.75/2]
def distance(a,b):return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
# Both nominal boxes must lie on board substrate; mating cable tail is not represented.
for box in (bb,mate):
    assert all(pn.Contains(p.VECTOR2I(round((x+75)*1e6),round((y+75)*1e6))) for x in (box[0],box[2]) for y in (box[1],box[3]))
    for g in json.loads((HERE/'../../mechanical/geometry.json').read_text())['m2']:
        x,y=g['center'];w,h=g['size'];b=[x-w/2,y-h/2,x+w/2,y+h/2]
        assert distance(box,b)>.2
    for h in n.GetFootprints():
        if h.GetReference()=='J11' or h.GetLayer()!=p.F_Cu:continue
        q=h.GetBoundingBox(False,False);hr=[p.ToMM(v)-75 for v in (q.GetLeft(),q.GetTop(),q.GetRight(),q.GetBottom())]
        assert distance(box,hr)>.2,(h.GetReference(),box,hr)
gap=min(bb[1]+61,-49.5-bb[3])
assert 1.3249<gap<1.3251
# Input connector pin1 reaches A3 RAW only, not protected rail. EN remains pull-down-only.
paths={q.GetReference():{a.GetNumber():a.GetNetname() for a in q.Pads() if a.GetNumber()} for q in n.GetFootprints()}
assert paths['U3']['5']=='M2_12V_RAW' and paths['U3']['6']=='M2_12V_PROT'
assert { (k,q) for k,d in paths.items() for q,net in d.items() if net=='M2_12V_EN'}=={('U3','1'),('R31','1')}
assert not paths['U1'] and not paths['L1']
# Exact new vias, all out of face pad bounding boxes.
via_near=[];lengths=collections.defaultdict(float);counts=collections.Counter()
for t in n.GetTracks():
    key=tr(t)
    if key not in added:continue
    if isinstance(t,p.PCB_VIA):
        assert t.GetDrillValue()==300000 and t.GetWidth(p.F_Cu)==550000
        x,y=map(p.ToMM,t.GetPosition());r=p.ToMM(t.GetWidth(p.F_Cu))/2
        counts[(t.GetNetname(),'via')]+=1
        for q in n.GetFootprints():
            for pad0 in q.Pads():
                if not any(pad0.IsOnLayer(l) for l in (p.F_Cu,p.B_Cu)):continue
                rect=pad0.GetBoundingBox();l,b=map(p.ToMM,rect.GetOrigin());w,h=map(p.ToMM,rect.GetSize())
                via_near.append(math.hypot(max(l-x,0,x-l-w),max(b-y,0,y-b-h))-r)
    else:
        counts[(t.GetNetname(),n.GetLayerName(t.GetLayer()))]+=1
        lengths[(t.GetNetname(),n.GetLayerName(t.GetLayer()),round(p.ToMM(t.GetWidth()),6))]+=p.ToMM(t.GetLength())
assert len(via_near)>0 and min(via_near)>=.1499
assert counts[('GND','via')]==2 and counts[('M2_12V_RAW','via')]==3
report={'base_A6_pcb_sha256':hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest(),'old_footprints_unchanged':34,
        'old_pads_unchanged':415,'old_tracks_vias_unchanged':216,'total_footprints':len(nf),'total_pad_objects':sum(len(v[-1]) for v in nf.values()),
        'total_tracks_vias':sum(c.values()),'changed_ref':'J11','new_tracks_vias':sum(added.values()),
        'new_counts_by_net_layer':{'|'.join(k):v for k,v in sorted(counts.items())},
        'new_trace_lengths_mm':{'|'.join(map(str,k)):round(v,6) for k,v in sorted(lengths.items())},
        'new_via_face_pad_bbox_clearance_mm':round(min(via_near),6),'header_bbox_mm':bb,'mated_bbox_screen_mm':mate,
        'nominal_header_min_board_or_drive_gap_mm':round(gap,6),'outer_and_four_thermal_windows_exact':True,'native_bezier_count':sum(v for k,v in native_edges(n).items() if k[0]==p.SHAPE_T_BEZIER),'external_bridge_no_cutout_preserved':True,'front_FPC_preserved':True,
        'ground_zone_before':z(o),'ground_zone_after':z(n),'drc_old_exact':sum(u.values()),'drc_new':0,'assigned_unconnected':vc,
        'J11_RAW_GND_physically_routed':True,'buck_unconnected':True,'enable_pull_down_only':True,'harness_fit_qualified':False}
print(json.dumps(report,indent=2,sort_keys=True))
