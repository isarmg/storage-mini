"""Actual XBF identity and new copper envelope screen; unchanged mechanical operands."""
import pathlib,json,sys,hashlib,math,cadquery as cq
R=pathlib.Path(__file__).resolve().parent;D=R.parent;src=pathlib.Path(sys.argv[1])
sha=hashlib.sha256(src.read_bytes()).hexdigest();A21=D/'control-j111-a21'
a21fit=json.loads((A21/'mechanical-fit.json').read_text());prior=json.loads((D/'integrated-power-study/mechanical-fit.json').read_text())
assert sha==a21fit['native_sha256']==prior['native_sha256']
assert (R/'parts.json').read_bytes()==(A21/'parts.json').read_bytes()
val=json.loads((R/'validation.json').read_text());assert val['all_original_footprint_and_pad_geometry_UUID_net_exact'] and val['outline_exact']
A=cq.Assembly.load(str(src),'XBF');native={n:o.obj.moved(o.loc)for n,o in A.objects.items()if o.obj is not None}
assert len(native)==93 and all(s.isValid()for s in native.values())
def box(v):return cq.Workplane().box(v[3]-v[0],v[4]-v[1],v[5]-v[2],centered=False).translate(v[:3]).val()
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
other={k:box(v)for k,v in prior['retained_board_boxes'].items()}
# Surface-copper thickness 35um is a deliberately explicit geometric sensitivity,
# not a validated stackup or manufacturing model. Through via stays within the board.
h=.035;res={}
for uid,t in val['new_copper_items'].items():
 cls,net,layer,pa,pb,*tail=t
 ax,ay=pa[0]+35,pa[1]+80;bx,by=pb[0]+35,pb[1]+80
 shapes=[]
 if cls=='PCB_VIA':
  shapes=[cq.Workplane('XY',origin=(ax,ay,12-h)).circle(.3).extrude(1.6+2*h).val()]
 else:
  z=13.6 if layer=='F.Cu' else 12-h;length=math.hypot(bx-ax,by-ay);assert length>0
  q=cq.Workplane().box(length,.2,h,centered=False).translate((0.,-.1,0.)).val().rotate((0,0,0),(0,0,1),math.degrees(math.atan2(by-ay,bx-ax))).translate((ax,ay,z))
  shapes=[q]+[cq.Workplane('XY',origin=(x,y,z)).circle(.1).extrude(h).val()for x,y in ((ax,ay),(bx,by))]
 assert all(q.isValid()for q in shapes)
 def hits(s):return {k:round(sum(overlap(q,v)for q in shapes),8)for k,v in s.items()if sum(overlap(q,v)for q in shapes)>.000001}
 r=dict(native=hits(native),other_board=hits(other));assert not r['native'] and not r['other_board'],(uid,r)
 res[uid]=r;print(uid,r,flush=True)
out=dict(native_sha256=sha,native_parts=len(native),native_all_valid=True,identical_parts_sha256=hashlib.sha256((R/'parts.json').read_bytes()).hexdigest(),identical_A21_geometry_report_sha256=hashlib.sha256((A21/'mechanical-fit.json').read_bytes()).hexdigest(),all_old_A21_body_connector_probe_operands_unchanged=True,nominal_copper_thickness_mm=h,nominal_track_and_via_new_envelopes=res,notes='A21 mechanical body and probe geometry identical by exact parts/footprint/outline identity. No repeated old probe intersections claimed. Actual CAD checked for new conservative surface-copper/via volume against all 93 native solids and other board envelopes. No production stackup or clearance qualification.')
(R/'mechanical-fit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
