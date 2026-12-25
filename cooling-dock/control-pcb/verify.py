#!/usr/bin/python3
"""Read back actual native board + independently exported schematic; compare intended pads."""
import pathlib,collections,json,re,pcbnew as p
R=pathlib.Path(__file__).resolve().parent
parts=json.loads((R/'parts.json').read_text());intent={(x['ref'],n):v for x in parts for n,v in x['pins'].items()}
board=p.LoadBoard(str(R/'DOCK-CTRL-A1.kicad_pcb'));actual={(f.GetReference(),a.GetNumber()):a.GetNetname() for f in board.GetFootprints() for a in f.Pads() if a.GetNetname()}
a=(R/'DOCK-CTRL-A1.net').read_text().split('\n\t(nets',1)[1];schematic={}
for block in re.split(r'\n\t\t\(net\n',a)[1:]:
 name=re.search(r'\(name "([^"]+)"\)',block)[1]
 for key in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)',block):schematic[key]=name.lstrip('/')
assert actual==intent,(set(actual.items())^set(intent.items()))
assert all(schematic.get(k)==v for k,v in intent.items())
d=json.loads((R/'drc.json').read_text());assert not d['violations'],d['violations']
result={'footprints':len(board.GetFootprints()),'pads':sum(len(f.Pads()) for f in board.GetFootprints()),'assigned_pads':len(actual),'nets':len(set(actual.values())),'schematic_pcb_exact_assigned_endpoint_agreement':True,'physical_DRC_violations':len(d['violations']),'unconnected_items':len(d['unconnected_items']),'track_or_via_count':len(board.GetTracks()),'zone_count':len(board.Zones()),'status':'placement and explicit logical connectivity study; no routed/qualified electrical implementation'}
(R/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
