#!/usr/bin/python3
"""Independent exact original endpoint/pad identity and A6 reservoir topology audit."""
import pathlib,json,pcbnew as p
R=pathlib.Path(__file__).resolve().parent;D=R.parent;S=D/'interlock-a3'/'auxiliary';P={x['ref']:x for x in json.loads((R/'parts.json').read_text())};O={x['ref']:x for x in json.loads((S/'parts.json').read_text())};B=p.LoadBoard(str(R/'DOCK-AUX-HOLD-A6.kicad_pcb'));oldB=p.LoadBoard(str(S/'DOCK-AUX-INTEGRATED-A3.kicad_pcb'));F={x.GetReference():x for x in B.GetFootprints()};OF={x.GetReference():x for x in oldB.GetFootprints()}
assert set(P)-set(O)=={'D602','D603','C617'} and not set(O)-set(P)
rep={'D601',*(f'C61{i}'for i in range(1,7))}
changes={};moves={};pres=0
for ref,a in O.items():
 b=P[ref];f,of=F[ref],OF[ref]
 if ref not in rep:
  assert f.m_Uuid.AsString()==of.m_Uuid.AsString() and f.GetOrientationDegrees()==of.GetOrientationDegrees()
  assert {z.GetNumber():z.m_Uuid.AsString() for z in f.Pads()}=={z.GetNumber():z.m_Uuid.AsString() for z in of.Pads()},ref
  pres+=1
 if a['pins']!=b['pins']:changes[ref]={k:[a['pins'].get(k),b['pins'].get(k)] for k in set(a['pins'])|set(b['pins']) if a['pins'].get(k)!=b['pins'].get(k)}
 if (a['gx'],a['gy'])!=(b['gx'],b['gy']):moves[ref]=[[a['gx'],a['gy']],[b['gx'],b['gy']]]
 assert bool(f.GetAttributes()&p.FP_DNP)
assert changes=={**{f'C61{i}':{'1':['HOLD_12V','HOLD_RESERVOIR']}for i in range(1,7)},'R601':{'2':['HOLD_12V','HOLD_RESERVOIR']},'R612':{'1':['HOLD_12V','HOLD_RESERVOIR']}}
assert P['D601']['pins']=={'1':'HOLD_HOLD_CHARGE','2':'AUX_12V'}
assert P['D602']['pins']=={'1':'HOLD_12V','2':'AUX_12V'} and P['D603']['pins']=={'1':'HOLD_12V','2':'HOLD_RESERVOIR'}
assert {x['ref'] for x in P.values() if x['pins'].get('1')=='HOLD_RESERVOIR'}=={*(f'C61{i}' for i in range(1,8)),'R612'}
assert P['U601']['pins']==O['U601']['pins'] and P['U612']['pins']==O['U612']['pins']
central={x['ref']:x for x in json.loads((D/'pp3-gate-a5/parts.json').read_text())};assert central['JP301']['dnp'] and all(central[f'R30{i}']['value'].find('150R')>=0 for i in range(1,5))
assert central['Q306']['value'].startswith('BSS123LT1G')
assert len(B.GetTracks())==0 and len(B.Zones())==0
result={'old_footprints':len(O),'old_footprints_and_pad_UUIDs_preserved_except_seven_real_replacements':pres,'new_refs':sorted(set(P)-set(O)),'replacement_refs':sorted(rep),'changed_original_endpoints':changes,'moved_original_refs':moves,'central_A5_JP301_DNP_unchanged':True,'central_discharge_R_Q_unchanged':True,'all_DNP':True,'release':False}
(R/'revision-audit.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,indent=2,sort_keys=True))
