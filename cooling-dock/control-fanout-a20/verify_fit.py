"""Native XBF nominal relocation fit, connector full axial sweep and diagnostic probe envelopes."""
import cadquery as cq,pathlib,sys,json,hashlib,math
R=pathlib.Path(__file__).resolve().parent;D=R.parent;src=pathlib.Path(sys.argv[1]);sha=hashlib.sha256(src.read_bytes()).hexdigest()
prior=json.loads((D/'integrated-power-study/mechanical-fit.json').read_text());assert sha==prior['native_sha256']
A=cq.Assembly.load(str(src),'XBF');native={n:o.obj.moved(o.loc)for n,o in A.objects.items()if o.obj is not None};assert len(native)==93
def box(v):return cq.Workplane().box(v[3]-v[0],v[4]-v[1],v[5]-v[2],centered=False).translate(v[:3]).val()
def cylinder(x,y,z,h,r=.75):return cq.Workplane('XY',origin=(x,y,z)).circle(r).extrude(h).val()
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
def bodies(P):
 out={}
 for a in P:
  if not a['h']:continue
  w,d,h=a['w'],a['d'],a['h'];w,d=(d,w)if a['angle']%180 else(w,d);x,y=a['gx'],a['gy'];z0,z1=(12-h-.1,12)if a.get('side')=='B'else(13.6,13.6+h)
  out[a['ref']]=[x-w/2,y-d/2,z0,x+w/2,y+d/2,z1]
 return out
oldP=json.loads((D/'control-observation-a19/parts.json').read_text());newP=json.loads((R/'parts.json').read_text())
old=bodies(oldP);new=bodies(newP);assert {k for k in old if old[k]!=new[k]}=={'C513','R511','R512','R513'}
other={k:box(q)for k,q in prior['retained_board_boxes'].items()}
def hits(g,shapes):return {k:round(v,6)for k,q in shapes.items()if(v:=overlap(g,q))>.001}
def report(g,bs,exclude=None):return dict(native=hits(g,native),other_boards=hits(g,other),same_board=hits(g,{k:box(v)for k,v in bs.items()if k!=exclude}))
def envelopes(r):
 j=new[r];x=(j[0]+j[3])/2;y=j[1]
 return [x-3.125,y-5.7,13.6,x+3.125,y,17.75],[x-3.375,y-10.7,13.6,x+3.375,y-5.7,18.]
plugs={r:envelopes(r)for r in ('J107','J108')}
plugshapes={r+':'+str(i):box(v)for r,pair in plugs.items()for i,v in enumerate(pair)}
res={}
for label,P,bs in [('old',oldP,old),('new',newP,new)]:
 out={}
 for r in ('C513','R511','R512','R513'):
  out[r]=report(box(bs[r]),bs,r)
 for r in ('J107','J108'):
  out[r]={'full_unseated_plug':report(box(plugs[r][0]),bs,r),'additional_5mm_axial_corridor':report(box(plugs[r][1]),bs,r)}
 for r in ('TP501','TP502','TP503'):
  a=next(a for a in P if a['ref']==r);x,y=a['gx'],a['gy'];g=cylinder(x,y,13.6,5)
  long=cylinder(x,y,13.6,25)
  out[r]={'centre_global':[x,y,13.6],'5mm_tip_clearance':report(g,bs),'5mm_tip_vs_full_plug_and_cable':hits(g,plugshapes),'25mm_vertical_sensitivity':report(long,bs),'25mm_vs_plug':hits(long,plugshapes)}
 res[label]=out;print(label,json.dumps(out,indent=2),flush=True)
assert all(not v for r in ('C513','R511','R512','R513')for v in res['new'][r].values())
assert all(not v for r in ('J107','J108')for k in ('full_unseated_plug','additional_5mm_axial_corridor')for v in res['new'][r][k].values())
assert all(not v for r in ('TP501','TP502','TP503')for k in ('5mm_tip_clearance','25mm_vertical_sensitivity')for v in res['new'][r][k].values())
assert all(not res['new'][r][k]for r in ('TP501','TP502','TP503')for k in ('5mm_tip_vs_full_plug_and_cable','25mm_vs_plug'))
out=dict(native_sha256=sha,native_parts=len(native),all_native_valid=all(q.isValid()for q in native.values()),old_moved={r:old[r]for r in ('C513','R511','R512','R513')},new_moved={r:new[r]for r in ('C513','R511','R512','R513')},fixed_connector_envelopes=plugs,nominal_results=res,probe_diameter_mm=1.5,short_probe_height_mm=5,vertical_sensitivity_height_mm=25,limitations='Nominal 5mm probe-tip clearance and longer vertical sensitivity, not verified instrument, enclosure access, cable routing, actual production fixture or tolerance. JST catalog conservative plug sweep; no supplier STEP. No actuation.')
(R/'mechanical-fit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
