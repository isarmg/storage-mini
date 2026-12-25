#!/usr/bin/python3
import json,collections,pathlib,re,pcbnew as p
R=pathlib.Path(__file__).resolve().parent;results={}
for name,parts,drc in [('DOCK-PD-PANEL-A4','panel-parts.json','drc.json')]:
 P=json.loads((R/parts).read_text());expected={(a['ref'],n):v for a in P for n,v in a.get('pins',{}).items()}
 B=p.LoadBoard(str(R/(name+'.kicad_pcb')));actual={(f.GetReference(),a.GetNumber()):a.GetNetname() for f in B.GetFootprints() for a in f.Pads() if a.GetNetname()}
 assert actual==expected,(name,set(actual.items())^set(expected.items()))
 a=(R/(name+'.net')).read_text().split('\n\t(nets',1)[1];schematic={}
 for block in re.split(r'\n\t\t\(net\n',a)[1:]:
  n=re.search(r'\(name "([^"]+)"\)',block)[1].lstrip('/')
  for key in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)',block):schematic[key]=n
 assert all(schematic.get(k)==v for k,v in expected.items()),(name,[(k,v,schematic.get(k))for k,v in expected.items()if schematic.get(k)!=v])
 d=json.loads((R/drc).read_text());v=collections.Counter(x['type'] for x in d['violations'])
 if 'PANEL' in name:
  assert v=={'hole_clearance':4,'clearance':3},v
  assert all(('0.1944 mm' in x['description'] and all('J1' in i['description'] for i in x['items'])) if x['type']=='hole_clearance' else ('0.1800 mm' in x['description'] and all('U3' in i['description'] for i in x['items'])) for x in d['violations'])
 else:assert not v,v
 assert not len(B.GetTracks()) and not len(B.Zones())
 assert all(f.GetAttributes()&p.FP_DNP for f in B.GetFootprints())
 results[name]={'footprints':len(B.GetFootprints()),'pads':sum(len(f.Pads()) for f in B.GetFootprints()),'assigned_unique_endpoints':len(actual),'nets':len(set(actual.values())),'schematic_netlist_matches_assigned_endpoints':True,'drc_violation_types':dict(v),'unconnected_items':len(d['unconnected_items']),'route_via_zone_count':0,'all_DNP':True}
(R/'validation.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
