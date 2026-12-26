"""A42 read-only targeted 45-component audit. Does not modify PCB, wiring or BOM."""
import argparse,json,re,csv,hashlib,math,collections,subprocess
from pathlib import Path
import pcbnew as p
H=Path(__file__).resolve().parent
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--board-dir',type=Path,default=H.parent);ap.add_argument('--raw-dir',type=Path);ap.add_argument('--output',type=Path,default=H);a=ap.parse_args()
B=a.board_dir;O=a.output;s=json.loads((H/'sources.json').read_text())
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
def gitblob(q):
 q=q.read_bytes();return hashlib.sha1(b'blob '+str(len(q)).encode()+b'\0'+q).hexdigest()
assert sha(B/'SM128-mainboard.kicad_pcb')==s['actual_PCB_sha256'] and gitblob(B/'SM128-mainboard.kicad_pcb')==s['actual_PCB_git_blob']
if (B/'height-audit-a41/rear-height-audit.csv').exists():
 q=B/'height-audit-a41/rear-height-audit.csv';assert gitblob(q)==s['previous_A41_CSV_git_blob']
 prev=set(x['ref'] for x in csv.DictReader(q.open()) if float(x['nominal_height_mm'])==.95 and x['package_evidence_status']=='unverified_manufacturer_height')
 assert len(prev)==45
else:prev=None
native=p.LoadBoard(str(B/'SM128-mainboard.kicad_pcb'));f={q.GetReference():q for q in native.GetFootprints()};meta={q['ref']:q for q in json.loads((B/'placement.json').read_text())['components']}
assert len(f)==675 and len(meta)==675 and not list(native.GetTracks()) and not list(native.Zones())
pads=[q for z in f.values() for q in z.Pads()];assert len(pads)==6003 and sum(q.GetNetCode()>0 for q in pads)==519 and len({q.GetNetname() for q in pads if q.GetNetCode()})==98
if a.raw_dir:
 for doc in s['source_PDFs']:
  fp=a.raw_dir/doc['name'];assert sha(fp)==doc['sha256']
  text=subprocess.check_output(['pdftotext','-layout',str(fp),'-'],text=True)
  if doc['name'].startswith('Murata'):
   page=text.split('\f')[189];m=re.search(r'GRM188R71E105KA12\s+1 uF\s+25Vdc\s+X7R \(EIA\)\s+0603\(1608M\)\s+0\.9\s+±10%',page);assert m
  else:
   assert 'larger than 1μF' in text and 'at least twice the input supply voltage' in text and '0.1μF or greater' in text and '1μF or greater' in text
refmap=s['unchanged_board_refs'];unknown={ref:g for g in s['unknown_groups'] for ref in g['refs']};assert len(unknown)==39 and set(unknown).isdisjoint(refmap)
target=set(refmap)|set(unknown);assert len(target)==45
all095={ref for ref,x in meta.items() if x['side']=='B' and x['h']==.95};assert len(all095)==69
# Independently reconstruct A41's unqualified 0.95 group from the actual PCB value strings.
prior_24={ref for ref in all095 if any(pn in meta[ref]['value'] for pn in ('GCJ188R72A104KA01','GRM188R71A105KA61','GRM188Z71A475ME15','GRM188Z71A106KA73'))}
assert len(prior_24)==24 and all095-prior_24==target
if prev is not None:assert target==prev
def xy(x):q=x.GetPosition();return (p.ToMM(q.x)-75,p.ToMM(q.y)-75)
def pad(fp,n):q=[q for q in fp.Pads() if q.GetNumber()==n];assert len(q)==1;return q[0]
rows=[]
for ref in sorted(target):
 n=f[ref];m=meta[ref];assert n.GetLayerName()=='B.Cu' and n.GetValue()==m['value'] and n.GetFPID().GetUniStringLibItemName()=='C_0603_1608Metric'
 pa,pb=pad(n,'1'),pad(n,'2');assert (p.ToMM(pa.GetSize().x),p.ToMM(pa.GetSize().y))==(.9,.95) and pa.GetSize()==pb.GetSize()
 row={'ref':ref,'native_uuid':n.m_Uuid.AsString(),'native_value':n.GetValue(),'group':m['group'],'front_back':n.GetLayerName(),'DNP':bool(n.GetAttributes()&p.FP_DNP),'pad1_net':pa.GetNetname(),'pad2_net':pb.GetNetname(),'cap_body_nominal_mm':m['h'],'associated_eFuse':'','pin_of_eFuse':'','cap_pad1_to_eFuse_pin_projection_mm':'','cap_pad2_to_eFuse_GND_projection_mm':'','evidence_and_next_gate':''}
 if ref in refmap:
  q=refmap[ref];u=f[q['device']];assert m['group']==q['group'] and 'TPS259470LRPWR' in u.GetValue() and u.GetLayerName()=='F.Cu' and bool(u.GetAttributes()&p.FP_DNP)
  assert row['DNP'] and row['pad1_net']==q['rail'] and row['pad2_net']=='GND' and '1uF 25V X7R 0603' in row['native_value']
  assert pad(u,q['device_pin']).GetNetname()==q['rail'] and pad(u,'8').GetNetname()=='GND'
  row.update(associated_eFuse=q['device'],pin_of_eFuse=q['device_pin'],cap_pad1_to_eFuse_pin_projection_mm=round(math.dist(xy(pa),xy(pad(u,q['device_pin']))),6),cap_pad2_to_eFuse_GND_projection_mm=round(math.dist(xy(pb),xy(pad(u,'8'))),6),evidence_and_next_gate=('IN: 25V covers 2× only up to Vin=12.5V; actual Vin maximum/transient/local loop and effective C must be proven' if q['direction']=='IN' else 'OUT: 1uF nominal ±10% not proof of ≥1uF local effective C; transient recommendation >1uF low ESR; load and local loop unverified'))
 else:
  assert not row['pad1_net'] and not row['pad2_net'] and 'TBD' in row['native_value'];row['evidence_and_next_gate']=unknown[ref]['gate']
 rows.append(row)
assert sum(bool(q['pad1_net']) for q in rows)==6 and sum(q['DNP'] for q in rows)==6
pts=s['web_visual_no_PDF_bytes']['approximate_curve_points_V_percent']
def interp(v):
 for (x,y),(xx,yy) in zip(pts,pts[1:]):
  if x<=v<=xx:return y+(yy-y)*(v-x)/(xx-x)
 raise ValueError(v)
illustrative=[{'voltage_V':v,'typical_curve_change_percent_approx':round(interp(v),1),'typical_nominal_1uF_capacitance_uF_approx':round(1+interp(v)/100,2),'twice_voltage_V':round(2*v,2),'25V_twice_voltage_headroom_V':round(25-2*v,2)} for v in (11.4,12,12.5,13.48)]
result={'parent':s['formal_parent'],'PCB_sha256':sha(B/'SM128-mainboard.kicad_pcb'),'all_0_95_rear':69,'A41_previously_screened_0_95':24,'A42_remaining':45,'all_45_native':True,'six_assigned_DNP':6,'unassigned_unknown':39,'known_IN':3,'known_OUT':3,'unknown_group_counts':{g['category']:len(g['refs']) for g in s['unknown_groups']},'Murata_old_nominal_model_height_mm':.95,'Murata_old_reference_note_height_mm':.95,'Murata_current_vendor_base_T_max_mm':.9,'Murata_capacitor_specific_DC_curve_obtained':False,'TDK_illustrative_curve_only':illustrative,'TDK_comparison_not_substituted':True,'isolation_margin_before_assembly_for_TDK_or_Murata_base_0_9_mm':.6,'absolute_local_effective_C_requirement_proven':False,'native_footprints':675,'native_pads':6003,'native_assigned_pad_objects':519,'native_nets':98,'tracks_vias_zones':[0,0,0],'PCB_or_BOM_altered':False,'production_or_energizing_qualified':False}
O.mkdir(parents=True,exist_ok=True)
with (O/'target45-audit.csv').open('w',newline='') as fh:
 w=csv.DictWriter(fh,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(O/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
