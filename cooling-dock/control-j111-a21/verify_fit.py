"""Actual 93-part probe/collision regression; historical conservative side envelope vs precise F.Fab mouth."""
import cadquery as cq,pathlib,sys,json,hashlib
R=pathlib.Path(__file__).resolve().parent;D=R.parent;src=pathlib.Path(sys.argv[1]);sha=hashlib.sha256(src.read_bytes()).hexdigest()
prior=json.loads((D/'integrated-power-study/mechanical-fit.json').read_text());assert sha==prior['native_sha256']
oldP=json.loads((D/'control-fanout-a20/parts.json').read_text());newP=json.loads((R/'parts.json').read_text())
A=cq.Assembly.load(str(src),'XBF');native={n:o.obj.moved(o.loc)for n,o in A.objects.items()if o.obj is not None};assert len(native)==93
print('native read',len(native),flush=True)
def box(v):return cq.Workplane().box(v[3]-v[0],v[4]-v[1],v[5]-v[2],centered=False).translate(v[:3]).val()
def cyl(x,y,h):return cq.Workplane('XY',origin=(x,y,13.6)).circle(.75).extrude(h).val()
def overlap(a,b):
 x,y=a.BoundingBox(),b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
def hits(g,shapes):return {k:round(w,6)for k,q in shapes.items()if(w:=overlap(g,q))>.001}
def bodies(P):
 out={}
 for a in P:
  if not a['h']or a['ref']=='J111':continue
  w,d,h=a['w'],a['d'],a['h'];w,d=(d,w)if a['angle']%180 else(w,d);x,y=a['gx'],a['gy'];z0,z1=(12-h-.1,12)if a.get('side')=='B'else(13.6,13.6+h)
  out[a['ref']]=box([x-w/2,y-d/2,z0,x+w/2,y+d/2,z1])
 return out
old=bodies(oldP);new=bodies(newP);old['J111']=box([93.4,93.875,13.6,97.45,102.125,17.85]);new['J111']=box([88.7,93.875,13.6,92.95,102.125,17.65])
other={k:box(q)for k,q in prior['retained_board_boxes'].items()}
hist=json.loads((D/'control-connectors-a17/mechanical-fit.json').read_text());a20=json.loads((D/'control-fanout-a20/mechanical-fit.json').read_text());a15=json.loads((D/'control-connectors-a15/vertical-fit.json').read_text())
top=json.loads((R/'top-fit-probe.json').read_text())
assert all(j['native_sha256']==sha for j in (hist,a20,a15,top))
cache={}
# Optional exact-native-operand reuse only for the actual prior (not adopted) trial; default recomputes all native intersections.
if '--reuse-initial' in sys.argv:
 j=json.loads((R/'initial-probe-trial-not-adopted.json').read_text());assert j['native_sha256']==sha and j['native_all_valid']
 for vv in j['historical_and_actual_side'].values():
  for v in vv.values():cache[tuple(v['bbox'])]=v['hits']['native']
 for ll in j['all_probe_results'].values():
  for r,v in ll.items():
   x,y,_=v['centre']
   for h in (5,25):cache[('probe',x,y,h)]=v['probes'][str(h)+'mm']['hits']['native']
def report(g,bs,key,exclude=None):
 if key not in cache:cache[key]=hits(g,native)
 return dict(native=cache[key],other_boards=hits(g,other),same_board=hits(g,{k:q for k,q in bs.items()if k!=exclude}))
histenv=hist['fixed_connector_envelopes']['J111']
correctenv=[[97.45,94.875,13.6,103.15,101.125,17.75],[103.15,94.625,13.6,108.15,101.375,18.]]
res={}
for name,env in [('historical_conservative',histenv),('actual_FFab_mouth',correctenv)]:
 res[name]={}
 for k,v in zip(('full_unseated_plug','additional_5mm_axial_corridor'),env):
  res[name][k]={'bbox':v,'hits':report(box(v),old,tuple(v),'J111')};print(name,k,res[name][k],flush=True)
# All new header/plug/axial native collision results were directly measured in top-fit-probe; same exact operand data.
# Re-evaluate actual new board bodies and other-board envelopes after relocation; old test lands have no physical body.
newtop={}
for k in ('header','seated','unseated','axial','combined'):
 q=top['results'][k];v=q['bbox'];newtop[k]={'bbox':v,'native_hits_exact_prior_operand':q['hits']['native'],'other_board_hits':hits(box(v),other),'same_board_hits':hits(box(v),{k:v for k,v in new.items()if k!='J111'})}
 assert all(not newtop[k][n]for n in ('native_hits_exact_prior_operand','other_board_hits','same_board_hits'))
def ribbon(z,sign):
 x,y=90.825,98.;rad=5.;p0=cq.Vector(x,y,z);pm=cq.Vector(x+sign*rad*(1-2**-.5),y,z+rad*2**-.5);p1=cq.Vector(x+sign*rad,y,z+rad);p2=cq.Vector(x+sign*(rad+5),y,z+rad)
 path=cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(p0,pm,p1),cq.Edge.makeLine(p1,p2)])
 q=cq.Workplane('XY',origin=(x,y,z)).rect(1.1,5.25).sweep(path,isFrenet=True).val();assert q.isValid()
 return q
ribbons={label+'_bend_'+('minus_X'if sign<0 else'plus_X'):ribbon(z,sign)for z,label in [(20.9,'seated'),(23.35,'unseated')]for sign in (-1,1)}
for k,q in ribbons.items():
 assert abs(q.Volume()-top['results'][k]['volume_mm3'])<1e-5
 newtop[k]={'volume_mm3':round(q.Volume(),6),'native_hits_exact_prior_operand':top['results'][k]['hits']['native'],'other_board_hits':hits(q,other),'same_board_hits':hits(q,{k:v for k,v in new.items()if k!='J111'})}
 assert all(not newtop[k][n]for n in ('native_hits_exact_prior_operand','other_board_hits','same_board_hits'))
newtopshapes={k:box(top['results'][k]['bbox'])for k in ('header','unseated','axial')};newtopshapes.update(ribbons)
# Exact unchanged earlier connector native geometry; recheck changed J111 physical body / new probe vs each envelope.
retain={}
for r,source in [('J107',a20),('J108',a20),('J109',hist),('J110',hist)]:
 for k,v in zip(('full_plug','axial'),source['fixed_connector_envelopes'][r]):retain[r+':'+k]=box(v)
for r in ('J118','J119'):
 for k,v in a15['connectors'][r].items():
  if not isinstance(v,dict)or 'envelope'not in v:continue
  if r=='J118'and k.startswith('top_')or r=='J119'and k=='old_side_plug':retain[r+':'+k]=box(v['envelope'])
unchanged_interface_changed_body_hits=hits(new['J111'],retain);print('retained interface changed J111 body hits',unchanged_interface_changed_body_hits,flush=True);assert not unchanged_interface_changed_body_hits
probe={}
for label,P,bs in [('old',oldP,old),('new',newP,new)]:
 o={}
 for r in ('TP333','TP335','TP336','TP339','TP501','TP502','TP503'):
  a=next(a for a in P if a['ref']==r);x,y=a['gx'],a['gy'];p={}
  for h in (5,25):
   g=cyl(x,y,h)
   p[str(h)+'mm']={'hits':report(g,bs,('probe',x,y,h)),'retained_interface_envelopes':hits(g,retain),'J111_top_and_bend_envelopes':hits(g,newtopshapes)if label=='new'else {}}
  o[r]={'centre':[x,y,13.6],'probes':p};print(label,r,p,flush=True)
 probe[label]=o
# 5mm approach passes all seven; 25mm old two compressor restrictions unchanged, never claim complete in-situ access.
for r,v in probe['new'].items():
 a=v['probes']['5mm'];assert all(not z for z in a['hits'].values())and not a['retained_interface_envelopes']and not a['J111_top_and_bend_envelopes'],(r,a)
 a=v['probes']['25mm'];o=probe['old'][r]['probes']['25mm']
 assert a['hits']['native']==o['hits']['native'] and not a['hits']['other_boards'] and not a['hits']['same_board'] and not a['retained_interface_envelopes'],(r,a,o)
 assert not {k:v for k,v in a['J111_top_and_bend_envelopes'].items()if 'plus_X'not in k},(r,a)
out=dict(native_sha256=sha,native_parts=len(native),native_all_valid=all(q.isValid()for q in native.values()),historical_and_actual_side=res,new_top=newtop,other_retained_interfaces_unchanged_inputs=True,new_J111_body_vs_prior_plug_and_wire_envelopes=unchanged_interface_changed_body_hits,all_probe_results=probe,probe_nominal_diameter_mm=1.5,probe_heights_mm=[5,25],preferred_nominal_wire_bend='minus_X (positive X conflicts with 25mm access; not a qualified actual wire path)',old_25mm_native_restrictions_exact_no_worsening=True,note='Original historical side envelope preserved; precise F.Fab body mouth world x97.45 on actual SM04 footprint. Re-run 93 native intersections for every old/new probe; unchanged A20 probe coordinates cached only by exact geometry. Top native shapes directly measured by top-fit-probe; same exact nominal operands; new board body collisions recalculated. No manufacturer STEP, actual wire bend radius, full enclosure access or tolerance/safety certification.')
(R/'mechanical-fit.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
