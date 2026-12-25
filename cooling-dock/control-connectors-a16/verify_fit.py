"""Actual 93-part dock XBF collision screen of C513 move and fixed AIR1 mating plus nominal cable corridor."""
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
old=bodies(D/'control-connectors-a15/parts.json');new=bodies(R/'parts.json');assert {k for k in old if old[k]!=new[k]}=={'C513'}
other={k:box(q)for k,q in prior['retained_board_boxes'].items()}
def hits(g,shapes):return {k:round(v,6)for k,q in shapes.items()if(v:=overlap(g,q))>.001}
def report(g,bs,exclude):return dict(native=hits(g,native),other_boards=hits(g,other),same_board=hits(g,{k:box(v)for k,v in bs.items()if k!=exclude}))
j=new['J107'];x=(j[0]+j[3])/2;y=j[1];plug=[x-3.125,y-5.7,13.6,x+3.125,y,17.75]
# Conservative entire extra axial extension; wider than genuine four-wire exits.
corridor=[x-3.375,y-10.7,13.6,x+3.375,y-5.7,18.0]
res={}
for label,bs in [('old',old),('new',new)]:
 res[label]={k:report(box(v),bs,exclude)for k,v,exclude in [('C513',bs['C513'],'C513'),('full_unseated_plug',plug,'J107'),('additional_axial_5mm_wire_corridor',corridor,'J107')]}
print(json.dumps(res,indent=2),flush=True)
assert not res['old']['full_unseated_plug']['native']
assert res['old']['full_unseated_plug']['same_board']=={'C513':0.486}
assert all(not v for k in ('C513','full_unseated_plug','additional_axial_5mm_wire_corridor')for v in res['new'][k].values()),res
out=dict(native_sha256=sha,native_parts=len(native),old_C513=old['C513'],new_C513=new['C513'],fixed_J107=j,plug=plug,axial_wire_corridor=corridor,nominal_results=res,manufacturer='JST GHR-04V-S 6.25x4.15x5.7mm; SSHL-002T-P0.2 AWG30-26 OD0.76–1.0mm, GH eGH.pdf pp2-3',limitations='Nominal full pre-engagement housing and 5 mm straight lead corridor; no supplier STEP, validated actual bend radius, manufacturing tolerances, harness egress or in-situ tool-access proof.')
(R/'mechanical-fit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
