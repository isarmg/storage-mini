"""Native A40 canonical placement, identity and nominal battery separation audit."""
from pathlib import Path
import json,hashlib,tempfile,contextlib,sys,shutil,subprocess,math,re,collections,csv
import pcbnew as p
from place import generate,FIXED
from placement_a40 import MOVES
H=Path(__file__).resolve().parent
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def uid(x):return x.m_Uuid.AsString()
def fpid(f):
 i=f.GetFPID();return i.GetUniStringLibNickname(),i.GetUniStringSubLibraryName(),i.GetUniStringLibItemName()
def xy(o):q=o.GetPosition();return (p.ToMM(q.x),p.ToMM(q.y))
def box(f):
 q=f.GetCourtyard(f.GetLayer()).BBox();return (p.ToMM(q.GetX())-75,p.ToMM(q.GetY())-75,p.ToMM(q.GetRight())-75,p.ToMM(q.GetBottom())-75)
def gap(a,b):return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
def drc(f):
 j=json.loads(f.read_text());assert len(j['violations'])==0 and len(j['unconnected_items'])==415
 return sorted(tuple(sorted(v['uuid'] for v in q['items'])) for q in j['unconnected_items'])
def split_board(s):
 pat=r'^\t\(footprint .*?^\t\)'
 blocks=re.findall(pat,s,flags=re.M|re.S);d={}
 for x in blocks:
  u=re.search(r'^\t\t\(uuid "([^"]+)"\)',x,re.M).group(1);assert u not in d;d[u]=x
 return d,re.sub(pat,'',s,flags=re.M|re.S)
def model_height(f):
 model=list(f.Models())
 if not model:return None
 assert len(model)==1
 q=model[0];assert q.m_Scale.z>0 and str(q.m_Offset)=='(0.0, 0.0, 0.0)' and str(q.m_Rotation)=='(0.0, 0.0, 0.0)'
 m=(H/q.m_Filename.replace('${KIPRJMOD}/','')).read_text()
 # These existing in-repo nominal VRML models use Box geometries only, in units of 2.54mm.
 tr=re.findall(r'Transform \{ translation ([-.\d]+) ([-.\d]+) ([-.\d]+).*?geometry Box \{ size ([-.\d]+) ([-.\d]+) ([-.\d]+)',m)
 assert len(tr)==m.count('geometry Box') and len(tr)>0
 return round(max((float(z)+float(sz)/2)*2.54*q.m_Scale.z for x,y,z,sx,sy,sz in tr),5)
# Only manufacturer package-height checks that were individually established.
official={
 **{r:(1.45,'TI SN74LVC1G11 DBV0006A, drawing 4214840/G, 08/2024; actual suffix pending') for r in MOVES},
 **{r:(1.1,'TI SN74LVC1G08 DCK package maximum') for r in ('U29','U30','U32','U70')},
 **{r:(1.1,'TI SN74LVC1G11 DCK0006A package maximum') for r in ('U67','U68','U69')},
 **{r:(1.1,'TI TCA4307 DGK0008A package maximum') for r in ('U74','U75','U76')},
 'C432':(.55,'TDK C1005X5R1V105K050BC candidate thickness maximum; order not frozen')
}
with tempfile.TemporaryDirectory(prefix='host-a40-native-') as td:
 R=Path(td);B=R/'a39';O=R/'a40';P=R/'a40-repeat'
 with contextlib.redirect_stdout(sys.stderr):generate(B,a39_only=True);generate(O);generate(P)
 assert sha(B/'SM128-mainboard.kicad_pcb')=='cce89a4c3ccac0f2cef1b950bdd1e486af34388f96317d73bb85f3fbaf3069b1'
 assert sha(B/'placement.json')=='b673ed89ed9ff87217ffbcff1b26be32e887846880dd54a4fb3bf4c00b773e3f'
 names=('SM128-mainboard.kicad_pcb','placement.json','placement-review.csv','a40-placement-bom.csv')
 for n in names:assert (O/n).read_bytes()==(P/n).read_bytes()==(H/n).read_bytes(),n
 for d in [B,O]:
  for n in ('SM128-mainboard.kicad_pro','SM128-mainboard.kicad_dru','fp-lib-table'):shutil.copyfile(H/n,d/n)
  for n in H.glob('*.pretty'):shutil.copytree(n,d/n.name)
  subprocess.run(['kicad-cli','pcb','drc','--format','json','-o',str(d/'drc.json'),str(d/'SM128-mainboard.kicad_pcb')],check=True,stdout=sys.stderr)
 assert drc(B/'drc.json')==drc(O/'drc.json')
 a=p.LoadBoard(str(B/'SM128-mainboard.kicad_pcb'));b=p.LoadBoard(str(O/'SM128-mainboard.kicad_pcb'))
 af={f.GetReference():f for f in a.GetFootprints()};bf={f.GetReference():f for f in b.GetFootprints()}
 assert set(af)==set(bf) and len(af)==675
 sa,ra=split_board((B/'SM128-mainboard.kicad_pcb').read_text());sb,rb=split_board((O/'SM128-mainboard.kicad_pcb').read_text())
 assert ra==rb and len(sa)==len(sb)==675 and set(sa)==set(sb)
 assert {x for x in sa if sa[x]!=sb[x]}=={uid(af[r]) for r in MOVES}
 counts=collections.Counter();ids=set();netnames=set();moved={}
 for r,f in af.items():
  g=bf[r];assert uid(f)==uid(g) and fpid(f)==fpid(g) and f.GetValue()==g.GetValue() and f.GetAttributes()==g.GetAttributes() and f.GetOrientationDegrees()==g.GetOrientationDegrees()
  pairs={uid(q):q for q in f.Pads()};other={uid(q):q for q in g.Pads()};assert pairs.keys()==other.keys()
  for k,q in pairs.items():
   t=other[k];assert (q.GetNumber(),q.GetNetCode(),q.GetNetname(),q.GetSize(),q.GetShape())==(t.GetNumber(),t.GetNetCode(),t.GetNetname(),t.GetSize(),t.GetShape())
   assert k not in ids;ids.add(k);counts['pads']+=1
   if t.GetNetCode():counts['assigned']+=1;netnames.add(t.GetNetname())
   if r in MOVES:
    assert q.GetLayerSet().Contains(p.B_Cu) and t.GetLayerSet().Contains(p.F_Cu) and not t.GetNetCode()
    ux,uy=xy(q);vx,vy=xy(t);fx,fy=xy(f);gx,gy=xy(g)
    assert abs((ux-fx)-(vx-gx))<1e-8 and abs((uy-fy)+(vy-gy))<1e-8
   else:assert xy(q)==xy(t) and q.GetLayerSet().FmtBin()==t.GetLayerSet().FmtBin()
  if r in MOVES:
   ox,oy,x,y=MOVES[r];assert xy(f)==(ox+75,oy+75) and xy(g)==(x+75,y+75)
   assert (f.GetLayerName(),g.GetLayerName())==('B.Cu','F.Cu') and r not in FIXED
   m=box(g);near=min((gap(m,box(t)),rr) for rr,t in bf.items() if rr!=r and (t.GetLayerName()=='F.Cu' or rr in ('H1','H2','H3','H4')))
   assert near[0]>=.5
   moved[r]={'old_xy':(ox,oy),'new_xy':(x,y),'uuid':uid(g),'pad_uuids':sorted(other),'minimum_courtyard_gap_mm':near[0],'nearest':near[1]}
  else:assert xy(f)==xy(g) and f.GetLayer()==g.GetLayer()
 assert counts=={'pads':6003,'assigned':519} and len(netnames)==98
 assert not list(a.GetTracks()) and not list(b.GetTracks()) and not list(a.Zones()) and not list(b.Zones())
 am=json.loads((B/'placement.json').read_text());bm=json.loads((O/'placement.json').read_text())
 ar={q['ref']:q for q in am['components']};br={q['ref']:q for q in bm['components']}
 for r,q in ar.items():
  if r in MOVES:
   _,_,x,y=MOVES[r];assert {**q,'x':x,'y':y,'side':'F'}==br[r]
  else:assert q==br[r]
 assert {k:v for k,v in am.items() if k not in ('components','revision')}=={k:v for k,v in bm.items() if k not in ('components','revision')}
 oldbom=(H/'a39-placement-bom.csv').read_bytes().splitlines();newbom=(O/'a40-placement-bom.csv').read_bytes().splitlines()
 assert len(oldbom)==len(newbom)==676
 assert {x.split(b',')[0].decode() for x,y in zip(oldbom,newbom) if x!=y}==set(MOVES)
 summaries={};audit=[]
 for label,meta,ff in [('A39',ar,af),('A40',br,bf)]:
  rear=[]
  for r,q in meta.items():
   if q['side']!='B':continue
   f=ff[r];h=q['h'];vh=model_height(f)
   if r in official:
    mh,source=official[r]
   else:mh,source=None,'not individually manufacturer-qualified'
   row={'revision':label,'ref':r,'group':q['group'],'value':q['value'],'xy_mm':[q['x'],q['y']],'nominal_h_mm':h,'VRML_max_z_mm':vh,'manufacturer_max_package_h_mm':mh,'manufacturer_evidence':source,'nominal_z_bottom_mm':round(23.5-h,5),'nominal_battery_clearance_mm':round(2.5-h,5),'nominal_above_isolation_zone_mm':round(1.5-h,5),'model_above_isolation_zone_mm':None if vh is None else round(1.5-vh,5),'max_package_above_isolation_zone_mm':None if mh is None else round(1.5-mh,5),'DNP':bool(f.GetAttributes()&p.FP_DNP)}
   rear.append(row);audit.append(row)
  summaries[label]={'rear_count':len(rear),'rear_nominal_height_counts':dict(sorted(collections.Counter(x['nominal_h_mm'] for x in rear).items())),'model_count':sum(x['VRML_max_z_mm'] is not None for x in rear),'missing_model_refs':[x['ref'] for x in rear if x['VRML_max_z_mm'] is None],'model_height_max_mm':max(x['VRML_max_z_mm'] for x in rear if x['VRML_max_z_mm'] is not None),'highest_nominal_h_mm':max(x['nominal_h_mm'] for x in rear),'nominal_battery_clearance_min_mm':min(x['nominal_battery_clearance_mm'] for x in rear),'nominal_above_isolation_zone_min_mm':min(x['nominal_above_isolation_zone_mm'] for x in rear),'individually_package_height_evidence_count':sum(x['manufacturer_max_package_h_mm'] is not None for x in rear),'known_package_max_margin_above_isolation_zone_mm':min(x['max_package_above_isolation_zone_mm'] for x in rear if x['max_package_above_isolation_zone_mm'] is not None),'unverified_manufacturer_count':sum(x['manufacturer_max_package_h_mm'] is None for x in rear)}
 result={'A39_sha256':sha(B/'SM128-mainboard.kicad_pcb'),'A40_hashes':{n:sha(O/n) for n in names},'two_independent_generations_equal':True,'native_footprint_blocks_unchanged':672,'native_all_other_records_equal':True,'native_outline_unchanged':True,'preserved_pad_uuids':6003,'preserved_footprint_uuids':675,'assigned_pad_objects':519,'distinct_nets':98,'DRC_violations_before_after':[0,0],'DRC_expected_unconnected_before_after':[415,415],'DRC_unconnected_uuid_sets_equal':True,'tracks_vias_zones':[0,0,0],'all_21_fixed_unchanged':True,'actual_Z_definition':{'battery_nominal_span_mm':[2,21],'reserved_insulation_span_mm':[21,22],'substrate_span_mm':[23.5,25.1],'first_VC_span_mm':[30,32]},'moved':moved,'rear_audit':summaries,'all_parts_max_height_qualification':False,'battery_or_Mylar_actual_manufacturing_qualified':False}
 if '--write-evidence' in sys.argv:
  (H/'a40-native-drc.json').write_bytes((O/'drc.json').read_bytes())
  (H/'a40-rear-component-height-audit.json').write_text(json.dumps(sorted(audit,key=lambda x:(x['revision'],x['ref'])),indent=2)+'\n')
 print(json.dumps(result,indent=2))
