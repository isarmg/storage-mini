"""Generate read-only native A41 height evidence CSV and summary. No circuit changes."""
import argparse,collections,csv,hashlib,json,math,re,subprocess
from pathlib import Path
import pcbnew as p
H=Path(__file__).resolve().parent
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--board-dir',type=Path,default=H.parent);ap.add_argument('--raw-dir',type=Path);ap.add_argument('--output',type=Path,default=H)
a=ap.parse_args();B=a.board_dir;O=a.output
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
board=B/'SM128-mainboard.kicad_pcb';assert sha(board)=='b774c2085c29148a51eaac26093c5a955627e1a40066de5b94c43d250c40cdb7'
meta=json.loads((B/'placement.json').read_text());prior=json.loads((B/'a40-rear-component-height-audit.json').read_text());prior={x['ref']:x for x in prior if x['revision']=='A40'}
assert len(prior)==460 and meta['board_top_z_candidate_mm']==25.1 and meta['pcb_thickness_mm']==1.6
native=p.LoadBoard(str(board));f={x.GetReference():x for x in native.GetFootprints()};r={x['ref']:x for x in meta['components'] if x['side']=='B'};assert len(f)==675 and r.keys()==prior.keys()
assert len([x for x in f.values() if x.GetLayer()==p.B_Cu])==460
assert not list(native.GetTracks()) and not list(native.Zones())
pads=[z for q in f.values() for z in q.Pads()];assert len(pads)==6003 and sum(z.GetNetCode()>0 for z in pads)==519 and len({z.GetNetname() for z in pads if z.GetNetCode()})==98
spec=json.loads((H/'sources.json').read_text());owner=spec['source_pdf'];mk={}
for g in spec['murata_groups']:
 for ref in g['refs']:
  assert ref not in mk and g['base'] in f[ref].GetValue()
  assert re.search(r'\b'+g['base']+r'(?:D)?\b',f[ref].GetValue())
  assert f[ref].GetFPID().GetUniStringLibItemName() in ('C_0603_1608Metric','C0603_1608Metric_A35','C_0402_1005Metric','C0402_1005Metric_A35')
  mk[ref]={'h':g['h'],'part':g['base'],'category':'local_original_base_part_max_T','sources':['murata'],'pages':[g['page']]}
assert len(mk)==62
for g in spec['discrete_groups']:
 for ref in g['refs']:
  assert ref not in mk and g['part'] in f[ref].GetValue() and g['footprint']==f[ref].GetFPID().GetUniStringLibItemName()
  mk[ref]=g
assert len(mk)==71
known=set(spec['previous_A40_evidence_refs']);assert len(known)==11 and known.isdisjoint(mk)
for ref in known:assert prior[ref]['manufacturer_max_package_h_mm'] is not None
# Optional source byte and text verification, without requiring the private source archive to be public.
if a.raw_dir:
 for src,v in owner.items():
  if not v['file']:continue
  q=a.raw_dir/v['file'];assert sha(q)==v['sha256'],src
  text=subprocess.check_output(['pdftotext','-layout',str(q),'-'],text=True)
  if src=='murata':
   pg=text.split('\f')
   for g in spec['murata_groups']:
    lines=[s for s in pg[g['page']-1].splitlines() if re.search(r'\b'+g['base']+r'\b',s)]
    assert len(lines)==1,(g['base'],lines)
    match=re.search(r'\b(?:0402\(1005M\)|0603\(1608M\))\s+([0-9.]+)',lines[0]);assert match and float(match.group(1))==g['h'],lines[0]
  elif src=='tps3700':assert 'TPS3700DDCR' in text and 'DDC' in text
  elif src=='ddc_drawing':assert 'DDC0006A' in text and '1.1 max height' in text
  elif src=='sn74lvc2g17':assert 'SN74LVC2G17DCKR' in text and 'DCK0006A' in text and '1.1 max height' in text
  elif src=='nts4172n':assert 'NTS4172NT1G' in text and 'CASE 419' in text # numeric table rendered visually, embedded as graphic
  elif src=='tps3430':assert 'TPS3430WDRCR' in text and 'DRC0010J' in text and '1 mm max height' in text
  elif src=='drc_r_drawing':assert 'DRC0010R' in text and '1 mm max height' in text
rows=[]
for ref,q in sorted(r.items()):
 n=f[ref];assert n.GetLayerName()=='B.Cu' and n.GetValue()==q['value'];assert math.isclose(p.ToMM(n.GetPosition().x)-75,q['x'],abs_tol=1e-6) and math.isclose(p.ToMM(n.GetPosition().y)-75,q['y'],abs_tol=1e-6)
 h=q['h'];old=prior[ref];assert h==old['nominal_h_mm'];assert bool(n.GetAttributes()&p.FP_DNP)==old['DNP']
 if ref in mk:
  g=mk[ref];mh=g['h'];label=g['category'];part=g['part'];source=';'.join(g['sources']);pages=';'.join(map(str,g['pages']))
 elif ref in known:
  mh=old['manufacturer_max_package_h_mm'];label='A40_previous_package_height_evidence';part='see A40';source='A40 prior evidence';pages=''
 else:
  mh=None;label='unverified_manufacturer_height';part='';source='';pages=''
 rows.append({'ref':ref,'native_footprint_id':n.GetFPID().GetUniStringLibNickname()+':'+n.GetFPID().GetUniStringLibItemName(),'native_footprint_uuid':n.m_Uuid.AsString(),'value':n.GetValue(),'DNP':old['DNP'],'nominal_height_mm':h,'VRML_z_mm':old['VRML_max_z_mm'],'manufacturer_height_mm':mh,'package_evidence_status':label,'manufacturer_part_identifier':part,'source_keys':source,'PDF_pages_1_indexed':pages,'isolating_envelope_top_margin_before_assembly_mm':None if mh is None else round(1.5-mh,5),'nominal_battery_top_gap_before_assembly_mm':None if mh is None else round(2.5-mh,5),'native_z_board_back_mm':23.5})
assert len(rows)==460
by=collections.Counter(x['package_evidence_status'] for x in rows)
levels={}
for h in sorted({x['nominal_height_mm'] for x in rows},reverse=True):
 sub=[x for x in rows if x['nominal_height_mm']==h];levels[str(h)]={'total':len(sub),'new_evidence':sum(x['ref'] in mk for x in sub),'A40_evidence':sum(x['ref'] in known for x in sub),'unknown':sum(x['manufacturer_height_mm'] is None for x in sub)}
assert levels['1.1']['unknown']==0 and levels['1.0']['unknown']==0
summary={'pinned_board_sha256':sha(board),'pinned_prior_A40_rear_audit_sha256':sha(B/'a40-rear-component-height-audit.json'),'native_footprints':675,'native_pads':6003,'assigned_pads':519,'named_nets':98,'native_tracks_vias_zones':[0,0,0],'rear_footprints':460,'A40_prior_evidence_count':11,'A41_additional_evidence_count':71,'category_counts':dict(sorted(by.items())),'new_local_pdf_h_values':69,'new_official_web_visual_height_count':1,'new_conditional_grade_outline_height_count':1,'levels':levels,'known_height_value_max_mm':max(x['manufacturer_height_mm'] for x in rows if x['manufacturer_height_mm'] is not None),'known_height_value_min_margin_to_reserved_isolation_top_mm':min(x['isolating_envelope_top_margin_before_assembly_mm'] for x in rows if x['isolating_envelope_top_margin_before_assembly_mm'] is not None),'active_native_rear_height_unknown_refs':[x['ref'] for x in rows if x['manufacturer_height_mm'] is None and not x['DNP']],'z_battery_nominal_span_mm':[2,21],'z_reserved_isolation_span_mm':[21,22],'native_STEP_board_substrate_span_mm':[23.5,25.1],'no_layout_or_mechanical_change':True,'entire_battery_assembly_qualified':False}
O.mkdir(parents=True,exist_ok=True)
with (O/'rear-height-audit.csv').open('w',newline='') as fp:
 w=csv.DictWriter(fp,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(O/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k!='active_native_rear_height_unknown_refs'},indent=2))
