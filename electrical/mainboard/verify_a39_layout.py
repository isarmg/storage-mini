"""A39 native design and canonical reconstruction validation; no electrical completion or manufacturing claim."""
from pathlib import Path
import argparse, contextlib, sys, tempfile, shutil, subprocess
import pcbnew as p, json,math,hashlib,collections,csv
from place import generate
H=Path(__file__).resolve().parent
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',type=Path,help='Optional directory for new DRC and rebuild evidence');args=ap.parse_args()
td=tempfile.TemporaryDirectory(prefix='host-a39-rebuild-');R=Path(td.name);B=R/'a38';O=R/'a39';O2=R/'a39-again'
with contextlib.redirect_stdout(sys.stderr):
    generate(B,a38_only=True);generate(O);generate(O2)
generated=('SM128-mainboard.kicad_pcb','placement.json','placement-review.csv','a39-placement-bom.csv')
for name in generated:
    assert (O/name).read_bytes()==(O2/name).read_bytes(),('A39 non-deterministic',name)
    assert (O/name).read_bytes()==(H/name).read_bytes(),('A39 canonical checked-in file mismatch',name)
assert hashlib.sha256((B/'SM128-mainboard.kicad_pcb').read_bytes()).hexdigest()=='8690ef3e178fc87ffe78978cabd840c2a883e4543be4539665ea45ee3187d6b0'
assert hashlib.sha256((B/'placement.json').read_bytes()).hexdigest()=='3d89c0b1340cefe22bbc78233535a8831b9341bcec76d1c6ba205cc683f474b6'
for d,report in ((B,'baseline-drc.json'),(O,'a39-native-drc.json')):
    for name in ('SM128-mainboard.kicad_pro','SM128-mainboard.kicad_dru','fp-lib-table'):
        shutil.copyfile(H/name,d/name)
    # Original footprint definitions are required for meaningful native DRC, not generic rules.
    for path in H.glob('*.pretty'):shutil.copytree(path,d/path.name)
    subprocess.run(['kicad-cli','pcb','drc','--format','json','-o',str(d/report),str(d/'SM128-mainboard.kicad_pcb')],check=True,stdout=sys.stderr)
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
old=(B/'SM128-mainboard.kicad_pcb').read_text();new=(O/'SM128-mainboard.kicad_pcb').read_text()
prefix='\n\t(footprint "C_0402_1005Metric"\n\t\t(layer "B.Cu")\n\t\t(uuid "425c0ab2-cd5e-4d61-8988-cac11701f57c")\n\t\t(at '
assert old.count(prefix+'114 109)')==1 and new.count(prefix+'106.25 107.5)')==1
assert new.replace(prefix+'106.25 107.5)',prefix+'114 109)',1)==old
a=p.LoadBoard(str(B/'SM128-mainboard.kicad_pcb'));b=p.LoadBoard(str(O/'SM128-mainboard.kicad_pcb'))
af={f.GetReference():f for f in a.GetFootprints()};bf={f.GetReference():f for f in b.GetFootprints()}
assert set(af)==set(bf) and len(af)==675
def uid(x):return x.m_Uuid.AsString()
def fpid(f):
 # LIB_ID is a SWIG proxy; its str() contains object identity rather than library identity.
 i=f.GetFPID();return i.GetUniStringLibNickname(),i.GetUniStringSubLibraryName(),i.GetUniStringLibItemName()
def xy(x):z=x.GetPosition();return p.ToMM(z.x),p.ToMM(z.y)
def box(f):
 c=f.GetCourtyard(f.GetLayer());assert c.OutlineCount()>0
 q=c.BBox();return [p.ToMM(q.GetX()),p.ToMM(q.GetY()),p.ToMM(q.GetRight()),p.ToMM(q.GetBottom())]
def gap(a,b):return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
def overlap(a,b):return a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]
pads=0;assigned=0;nets=set();pad_ids=set();fp_ids=set()
for ref, f in af.items():
 g=bf[ref]
 assert uid(f)==uid(g) and f.GetAttributes()==g.GetAttributes() and f.GetLayerName()==g.GetLayerName() and f.GetOrientationDegrees()==g.GetOrientationDegrees()
 assert fpid(f)==fpid(g) and f.GetValue()==g.GetValue(),ref
 fp_ids.add(uid(g))
 dx,dy=([106.25-114,107.5-109] if ref=='C432' else [0,0])
 assert tuple(round(y-x,6) for x,y in zip(xy(f),xy(g)))==(dx,dy),ref
 x={uid(q):q for q in f.Pads()};y={uid(q):q for q in g.Pads()};assert x.keys()==y.keys()
 for k,z in x.items():
  q=y[k];assert z.GetNumber()==q.GetNumber() and z.GetNetCode()==q.GetNetCode() and z.GetNetname()==q.GetNetname() and z.GetSize()==q.GetSize() and z.GetLayerSet().FmtBin()==q.GetLayerSet().FmtBin()
  assert tuple(round(v-u,6) for u,v in zip(xy(z),xy(q)))==(dx,dy),(ref,k)
  pads+=1;pad_ids.add(k)
  if q.GetNetCode()>0:assigned+=1;nets.add(q.GetNetname())
assert (pads,len(pad_ids),len(fp_ids),assigned,len(nets))==(6003,6003,675,519,98)
assert not list(a.GetTracks()) and not list(b.GetTracks()) and not list(a.Zones()) and not list(b.Zones())
assert a.GetCopperLayerCount()==b.GetCopperLayerCount()==10 and p.ToMM(a.GetDesignSettings().GetBoardThickness())==p.ToMM(b.GetDesignSettings().GetBoardThickness())==1.6
# Actual native courtyard geometry bounds are conservative; nearest same-face objects and four fixed mounting holes included.
target=next(q for q in bf['U16'].Pads() if q.GetNumber()=='42')
bbox=box(bf['C432']);others=[]
for r,f in bf.items():
 if r=='C432' or (f.GetLayerName()!='B.Cu' and r not in ('H1','H2','H3','H4')):continue
 v=box(f);assert not overlap(v,bbox),(r,v,bbox);others.append((gap(v,bbox),r))
nearest=min(others);assert nearest[0]>=.20-1e-9
m=json.loads((B/'placement.json').read_text());n=json.loads((O/'placement.json').read_text());oldmeta={q['ref']:q for q in m['components']};newmeta={q['ref']:q for q in n['components']};assert len(oldmeta)==len(newmeta)==675
for r,c in oldmeta.items():
 if r=='C432':assert {**c,'x':31.25,'y':32.5}==newmeta[r]
 else:assert c==newmeta[r]
assert {k:v for k,v in m.items() if k not in ('components','revision')}=={k:v for k,v in n.items() if k not in ('components','revision')}
outline=n['base_outline'];cx=[bbox[0]-75,bbox[2]-75];cy=[bbox[1]-75,bbox[3]-75]
assert all((v[0]-u[0])*(y-u[1])-(v[1]-u[1])*(x-u[0])>=-1e-6 for x in cx for y in cy for u,v in zip(outline,outline[1:]+outline[:1]))
def fixed_geometry(r):return {'xy_relative_mm':[p-75 for p in xy(bf[r])],'side':bf[r].GetLayerName(),'orientation_deg':bf[r].GetOrientationDegrees(),'nominal_height_mm':newmeta[r]['h']}
for f in ('SM128-mainboard.kicad_pro','SM128-mainboard.kicad_dru','fp-lib-table'):assert (B/f).read_bytes()==(O/f).read_bytes()
def drc(f):
 j=json.loads(f.read_text());assert len(j['violations'])==0 and len(j['unconnected_items'])==415
 return sorted(tuple(sorted(v['uuid'] for v in q['items'])) for q in j['unconnected_items'])
assert drc(B/'baseline-drc.json')==drc(O/'a39-native-drc.json')
for r in ('J1','J2','J8','J3','J4','U1','U21','U22','U23','U24','U26'): assert xy(af[r])==xy(bf[r])
btb=[xy(bf[r]) for r in ('J1','J8','J2')];assert [btb[i+1][0]-btb[i][0] for i in range(2)]==[30,30]
assert xy(bf['J4'])[0]-xy(bf['J3'])[0]==76
basebbox=b.GetBoardEdgesBoundingBox()
h={side:max(row['h'] for row in n['components'] if row['side']==side) for side in ('F','B')}
c=bf['C432'];moved={'reference':'C432','native_footprint_uuid':uid(c),'pad_uuids':sorted(uid(q) for q in c.Pads()),'attributes_unchanged':c.GetAttributes(),'unassigned_pads':sum(q.GetNetCode()==0 for q in c.Pads()),'old_center_relative_mm':[v-75 for v in xy(af['C432'])],'new_center_relative_mm':[v-75 for v in xy(c)],'U16_pin42_native_xy_mm':xy(target),'old_pin_projection_distance_mm':math.dist(xy(af['C432']),xy(target)),'new_pin_projection_distance_mm':math.dist(xy(c),xy(target)),'native_b_courtyard_bbox_mm':bbox,'minimum_sameface_courtyard_bbox_gap_mm':nearest[0],'nearest':nearest[1],'height_mm':newmeta['C432']['h']}
result=dict(pinned_base_board_sha256=sha(B/'SM128-mainboard.kicad_pcb'),proposed_board_sha256=sha(O/'SM128-mainboard.kicad_pcb'),raw_board_exact_single_footprint_at_change=True,unchanged_native_footprint_blocks=674,all_pad_uuids_preserved=len(pad_ids),all_footprint_uuids_preserved=len(fp_ids),assigned_pad_objects=assigned,distinct_assigned_nets=len(nets),track_objects=0,via_objects=0,zone_objects=0,DRC_before_after_violations=[0,0],DRC_before_after_expected_unconnected=[415,415],unconnected_item_UUID_sets_exact=True,native_board_edge_bbox_mm=[p.ToMM(basebbox.GetWidth()),p.ToMM(basebbox.GetHeight())],base_outline_limits_mm=[[min(q[i] for q in outline),max(q[i] for q in outline)] for i in (0,1)],native_board_thickness_mm=1.6,native_copper_layer_count=10,fixed_refs={r:fixed_geometry(r) for r in ('J1','J8','J2','J3','J4','U1','U21','U22','U23','U24','U26')},BTB_adjacent_pitch_mm=30,USB_C_pitch_mm=76,nominal_height_by_side_mm=h,nominal_all_board_top_clearance_mm=round(30-n['board_top_z_candidate_mm']-h['F'],6),nominal_all_board_bottom_clearance_mm=round(n['board_top_z_candidate_mm']-1.6-h['B']-22,6),move=moved,manufacturing_qualified=False)
result['canonical_generate_from_A34_template_verified']=True
result['A38_historical_generate_bytes_match_pinned']=True
result['A39_independent_double_generate_byte_identical']=True
result['canonical_output_sha256']={name:sha(O/name) for name in generated}
result['A38_placement_sha256']=sha(B/'placement.json')
result['A39_bom_only_existing_C432_row_diff']=True
oldbom=(H/'a38-placement-bom.csv').read_bytes().splitlines(keepends=True)
newbom=(O/'a39-placement-bom.csv').read_bytes().splitlines(keepends=True)
assert len(oldbom)==len(newbom)==676
delta=[(x,y) for x,y in zip(oldbom,newbom) if x!=y]
assert len(delta)==1 and delta[0][0].startswith(b'C432,') and delta[0][1].startswith(b'C432,')
result['A39_seed_bom_row_before_after_count']=len(delta)
if args.output:
    args.output.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(O/'a39-native-drc.json',args.output/'a39-layout-drc.json')
    (args.output/'a39-layout-rebuild.json').write_text(json.dumps({'historical_A38_sha256':sha(B/'SM128-mainboard.kicad_pcb'),'two_independent_A39_generated':result['canonical_output_sha256'],'all_A39_outputs_byte_identical':True,'all_A39_outputs_match_checked_in':True},indent=2)+'\n')
print(json.dumps(result,indent=2))
