"""Actual 93-part dock XBF collision screen of R330/R331 moves and fixed J109/J110/J111 mating plus nominal cable corridor."""
import cadquery as cq,pathlib,sys,json,hashlib,math
R=pathlib.Path(__file__).resolve().parent;D=R.parent;src=pathlib.Path(sys.argv[1]);sha=hashlib.sha256(src.read_bytes()).hexdigest()
prior=json.loads((D/'integrated-power-study/mechanical-fit.json').read_text());assert sha==prior['native_sha256']
A=cq.Assembly.load(str(src),'XBF');native={n:o.obj.moved(o.loc)for n,o in A.objects.items()if o.obj is not None}
def box(v):return cq.Workplane().box(v[3]-v[0],v[4]-v[1],v[5]-v[2],centered=False).translate(v[:3]).val()
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
def bodies(path):
 out={}
 for a in json.loads(path.read_text()):
  if not a['h']:continue
  w,d,h=a['w'],a['d'],a['h'];w,d=(d,w)if a['angle']%180 else(w,d);x,y=a['gx'],a['gy'];z0,z1=(12-h-.1,12)if a.get('side')=='B'else(13.6,13.6+h)
  out[a['ref']]=[x-w/2,y-d/2,z0,x+w/2,y+d/2,z1]
 return out
old=bodies(D/'control-connectors-a16/parts.json');new=bodies(R/'parts.json');assert {k for k in old if old[k]!=new[k]}=={'R330','R331'}
other={k:box(q)for k,q in prior['retained_board_boxes'].items()}
def hits(g,shapes):return {k:round(v,6)for k,q in shapes.items()if(v:=overlap(g,q))>.001}
def report(g,bs,exclude):return dict(native=hits(g,native),other_boards=hits(g,other),same_board=hits(g,{k:box(v)for k,v in bs.items()if k!=exclude}))
def envelope(r):
 j=new[r];x=(j[0]+j[3])/2;y=(j[1]+j[4])/2
 if r=='J111':return [j[3],y-3.125,13.6,j[3]+5.7,y+3.125,17.75],[j[3]+5.7,y-3.375,13.6,j[3]+10.7,y+3.375,18.]
 return [x-3.125,j[1]-5.7,13.6,x+3.125,j[1],17.75],[x-3.375,j[1]-10.7,13.6,x+3.375,j[1]-5.7,18.]
def gap(a,b):return math.hypot(*[max(a[i]-b[i+3],b[i]-a[i+3],0)for i in range(2)])
res={}
for label,bs in [('old',old),('new',new)]:
 res[label]={r:report(box(bs[r]),bs,r)for r in ('R330','R331')}
 for r in ('J109','J110','J111'):
  plug,wire=envelope(r);res[label][r]={'full_unseated_plug':report(box(plug),bs,r),'additional_axial_5mm_wire_corridor':report(box(wire),bs,r),'receiver_resistor_body_to_plug_gap_mm':{k:gap(bs[k],plug)for k in ('R330','R331')}}
 print(label,json.dumps(res[label],indent=2),flush=True)
assert res['old']['J110']['full_unseated_plug']['same_board']=={'R330':.481,'R331':.832}
assert all(not v for k in ('R330','R331')for v in res['new'][k].values())
assert all(not v for k in ('full_unseated_plug','additional_axial_5mm_wire_corridor')for v in res['new']['J110'][k].values())
assert all(res['new'][r][k]==res['old'][r][k]for r in ('J109','J111')for k in ('full_unseated_plug','additional_axial_5mm_wire_corridor'))
out=dict(native_sha256=sha,native_parts=len(native),old_moved={r:old[r]for r in ('R330','R331')},new_moved={r:new[r]for r in ('R330','R331')},fixed_connector_envelopes={r:envelope(r)for r in ('J109','J110','J111')},nominal_results=res,manufacturer='JST GHR-04V-S 6.25x4.15x5.7mm; SSHL-002T-P0.2 AWG30-26 OD0.76–1.0mm, GH eGH.pdf pp2-3',limitations='Nominal full pre-engagement housing and 5 mm straight lead corridor; no supplier STEP, validated actual bend radius, manufacturing tolerances, harness egress or in-situ tool-access proof.')
(R/'mechanical-fit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
