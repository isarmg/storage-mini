"""Real KiCad objects and physical cluster regression; A23 diagnostic-only."""
import pathlib,json,pcbnew as p,sys,re,math,hashlib
R=pathlib.Path(__file__).resolve().parent;D=R.parent
sys.path.insert(0,str(D/'control-connectors-a15'))
from search import dist,rect,xy
A=p.LoadBoard(str(D/'control-j111-a21/DOCK-CENTRAL-J111-A21.kicad_pcb'));B=p.LoadBoard(str(R/'DOCK-CENTRAL-WDO-A23.kicad_pcb'))
A.BuildConnectivity();B.BuildConnectivity();FA={f.GetReference():f for f in A.GetFootprints()};FB={f.GetReference():f for f in B.GetFootprints()};assert FA.keys()==FB.keys()and len(FA)==290
def uid(q):return q.m_Uuid.AsString()
def fp(f):return(uid(f),f.GetValue(),str(f.GetFPID().GetLibItemName()),xy(f.GetPosition()),f.GetOrientationDegrees(),f.GetAttributes(),f.IsFlipped())
def pads(f):return {uid(q):(q.GetNumber(),q.GetNetname(),xy(q.GetPosition()),xy(q.GetSize()),xy(q.GetDrillSize()),q.GetShape(),q.GetAttribute(),tuple(q.GetLayerSet().Seq()),q.GetOrientationDegrees())for q in f.Pads()}
for r,f in FA.items():assert fp(f)==fp(FB[r]) and pads(f)==pads(FB[r])and f.GetAttributes()&p.FP_DNP
def item(t):
 v=(t.GetClass(),t.GetNetname(),t.GetLayerName(),xy(t.GetStart()),xy(t.GetEnd()))
 if t.GetClass()=='PCB_VIA':
  q=p.Cast_to_PCB_VIA(t);return v+(q.GetWidth(p.F_Cu),q.GetDrillValue(),q.TopLayer(),q.BottomLayer())
 return v+(t.GetWidth(),)
old={uid(t):item(t)for t in A.GetTracks()};new={uid(t):item(t)for t in B.GetTracks()};assert len(old)==903 and old.keys()<=new.keys() and all(new[k]==v for k,v in old.items())and not B.Zones()
adds={uid(t):t for t in B.GetTracks()if uid(t)not in old};assert len(adds)==8 and all(t.GetNetname()=='CTRL_WD_OK'for t in adds.values())
assert sum(t.GetClass()=='PCB_VIA' for t in adds.values())==2
assert all(t.GetLayer()in(p.F_Cu,p.B_Cu)for t in adds.values()if t.GetClass()!='PCB_VIA')
def outline(b):return sorted((uid(v),v.GetShape(),xy(v.GetStart()),xy(v.GetEnd()))for v in b.GetDrawings())
assert outline(A)==outline(B)
def group(b,F,r,k):
 q=next(q for q in F[r].Pads()if q.GetNumber()==k)
 return sorted(set((i.GetParentFootprint().GetReference(),i.GetNumber())for i in b.GetConnectivity().GetConnectedItems(q)if isinstance(i,p.PAD)))
target={('U104','8'),('R121','2'),('U101','16')}
orig_pad=next(q for q in FA['U101'].Pads()if q.GetNumber()=='16')
source=(32.3,33.6)
assert orig_pad.GetEffectiveShape(p.F_Cu).Collide(p.VECTOR2I(*[p.FromMM(x)for x in source]))
assert any(t.GetClass()!='PCB_VIA' and math.dist(xy(t.GetStart()),source)<1.1e-6 for t in adds.values())

before={};after={}
for r,f in FA.items():
 for q in f.Pads():
  if not q.GetNetname():continue
  k=(r,q.GetNumber());g1=group(A,FA,*k);g2=group(B,FB,*k)
  if k in target:
   assert set(g2)==target;before[r+'.'+q.GetNumber()]=g1;after[r+'.'+q.GetNumber()]=g2
  else:assert g1==g2,(k,g1,g2)
assert set(before['U101.16'])=={('U101','16')} and set(before['R121.2'])==target-{('U101','16')}
isolated={r+'.'+q.GetNumber():group(B,FB,r,q.GetNumber())for r,f in FB.items()for q in f.Pads()if q.GetNetname()=='CTRL_WD_OK'and (r,q.GetNumber())not in target}
assert all(v==[tuple(k.split('.'))]for k,v in isolated.items())
# The actual existing low-voltage return/supply clusters remain shared; no ground plane or source qualification.
supply=group(B,FB,'U101','6');gnd=group(B,FB,'U101','7')
assert ('U104','1')in supply and ('U104','5')in gnd and ('R121','1')in supply
def high(n):return n in {'GATE_COMMON_SOURCE','GATE_MON_ISO5','GATE_MON_ISO_OK','GATE_MON_VLOW_REF','GATE_MON_VACTIVE_REF','HGATE_MON_DIV','DGATE_MON_DIV','GATE_GATE_Q1','GATE_GATE_Q2','GATE_DGATE','GATE_HGATE','GATE_VS_OR','GATE_VCAP','GATE_CONVERTER_VBUS_ISOLATED','GATE_PORT_VBUS_ISOLATED','GATE_OV_SPLIT','GATE_OV_BROAD','GATE_DISCH_DRAIN','GATE_DSEG1','GATE_DSEG2','GATE_DSEG3','PORT_SAFE0_DIV','48V_RAW','BAT_48V_GUARDED','VBUS_RAW','PPHV_ISOLATED','CTRL_HOST_COM','CTRL_HOST_NO','CTRL_COMP_COM','CTRL_COMP_NO'}or 'FLOAT'in n or '48V'in n or 'VBUS'in n
hp=[];hb=[];allpads=[]
existing_high_copper=[k for k,t in old.items()if high(t[1])]
assert not existing_high_copper
for r,f in FB.items():
 hi=[q for q in f.Pads()if high(q.GetNetname())or(r=='U507'and q.GetNumber()in tuple(str(k)for k in range(1,9)))]
 if hi:hb.append((r,rect(f.GetCourtyard(p.B_CrtYd if f.IsFlipped()else p.F_CrtYd).BBox())))
 hp.extend((r,q.GetNumber(),q.GetNetname(),rect(q.GetBoundingBox()))for q in hi)
 allpads.extend((r,q.GetNumber(),rect(q.GetBoundingBox()))for q in f.Pads())
nearbody=[];nearpad=[];via_clear=[];length=0
for k,t in sorted(adds.items()):
 a,b=xy(t.GetStart()),xy(t.GetEnd());isvia=t.GetClass()=='PCB_VIA';rad=p.ToMM(p.Cast_to_PCB_VIA(t).GetWidth(p.F_Cu))/2 if isvia else p.ToMM(t.GetWidth())/2
 nearbody.extend((dist(a,b,v)-rad,r,k)for r,v in hb)
 nearpad.extend((dist(a,b,v)-rad,r,n,net,k)for r,n,net,v in hp)
 if isvia:
  q=p.Cast_to_PCB_VIA(t); assert p.ToMM(q.GetDrillValue())==.3 and p.ToMM(q.GetWidth(p.F_Cu))==.6
  via_clear.extend((dist(a,b,v)-rad,r,n,k)for r,n,v in allpads)
 else:length+=math.dist(a,b)
assert min(nearbody)[0]>=5.33 and min(nearpad)[0]>=1.0 and min(via_clear)[0]>=.2-1e-7
P=json.loads((R/'parts.json').read_text());expected={(a['ref'],k):v for a in P for k,v in a['pins'].items()}
s=(R/'DOCK-CENTRAL-WDO-A23.net').read_text().split('\n\t(nets',1)[1];actual={}
for block in re.split(r'\n\t\t\(net\n',s)[1:]:
 n=re.search(r'\(name "([^"]+)"\)',block)[1].lstrip('/')
 for k in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)',block):actual[k]=n
assert {k:v for k,v in actual.items()if not v.startswith('unconnected-')}==expected
drc=json.loads((R/'drc.json').read_text());assert not drc['violations']
old_drc=json.loads((D/'control-j111-a21/drc.json').read_text())
def drc_keys(d):return {tuple(sorted(i['uuid']for i in u['items'])):[i['description']for i in u['items']]for u in d['unconnected_items']}
dk_old,dk_new=drc_keys(old_drc),drc_keys(drc)
delta_removed={','.join(k):dk_old[k]for k in sorted(dk_old.keys()-dk_new.keys())}
delta_added={','.join(k):dk_new[k]for k in sorted(dk_new.keys()-dk_old.keys())}
result=dict(footprints=len(FB),pads=sum(len(f.Pads())for f in FB.values()),all_DNP=True,all_original_footprint_and_pad_geometry_UUID_net_exact=True,old_copper_UUID_geometry_net_exact=len(old),new_copper_items={k:item(t)for k,t in sorted(adds.items())},added_tracks=6,added_vias=2,zones=len(B.Zones()),outline_exact=True,only_intended_old_clusters_merged=True,before=before,after=after,other_wdo_pads_still_singleton=isolated,shared_native_power_cluster=supply,shared_native_return_cluster=gnd,source_start_inside_original_effective_pad=True,source_start_pcb_mm=source,source_original_pad_center=xy(orig_pad.GetPosition()),source_original_pad_dimensions=xy(orig_pad.GetSize()),wire_length_mm=round(length,6),existing_high_domain_copper_objects=len(existing_high_copper),high_body_count=len(hb),high_pad_count=len(hp),min_high_body_clearance_mm=min(nearbody),min_high_pad_clearance_mm=min(nearpad),min_via_annulus_to_any_pad_mm=min(via_clear),schematic_endpoints=len(actual),assigned_endpoints=len(expected),physical_drc_violations=len(drc['violations']),global_unconnected=len(drc['unconnected_items']),old_global_unconnected=len(old_drc['unconnected_items']),unconnected_report_pair_delta_removed=delta_removed,unconnected_report_pair_delta_added=delta_added,actual_watchdog_valid=False,execution_enabled=False)
(R/'validation.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,indent=2))
