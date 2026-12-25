#!/usr/bin/python3
import json,pathlib
R=pathlib.Path(__file__).resolve().parent
base=json.loads((R/'../pd-source-study/mechanical-fit.json').read_text())
P=json.loads((R/'panel-parts.json').read_text()); A=json.loads((R/'../pd-source-study/panel-parts.json').read_text())
old={p['ref']:p for p in A};actual={}
for a in P:
 if a['ref'] in old:
  for k in ('x','y','w','d','h','angle','side'):assert a[k]==old[a['ref']][k]
 if a['h']:
  w,d,h=a['w'],a['d'],a['h'];z=15.07-h if a['side']=='B' else 16.67
  bounds=[14-a['y']-d/2,112+a['x']-w/2,z,14-a['y']+d/2,112+a['x']+w/2,z+h]
  if a['ref']!='J1':
   assert all(bounds[i]>=[3.5,112,13.32][i]-1e-6 and bounds[i+3]<=[14,138,19.93][i]+1e-6 for i in range(3)),(a['ref'],bounds)
  actual[a['ref']]=bounds
assert not base['panel_board_intersections_except_PD_placeholder'] and not any(base['panel_body_intersections_except_PD_placeholder'].values())
d={'native_sha256':base['native_sha256'],'original_part_count':base['original_part_count'],'same_panel_envelope_as_A1':True,'old_component_positions_unchanged':True,'new_body_bounds':{r:b for r,b in actual.items() if r not in old},'inherited_actual_XBF_envelope_gate':base['panel_body_intersections_except_PD_placeholder'],'note':'All new bodies fit entirely in A1 envelope already checked against 93 original XBF pieces; mounting, harness, tolerances, thermal, and manufacturing not qualified.'}
print(json.dumps(d,indent=2));(R/'mechanical-fit.json').write_text(json.dumps(d,indent=2)+'\n')
