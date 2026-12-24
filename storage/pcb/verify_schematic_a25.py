"""Check actual exported schematic netlist against original PCB pin readback."""
from pathlib import Path
import csv,xml.etree.ElementTree as E,json,sys
H=Path(__file__).resolve().parent
results={}
for page,path in zip(['input-buck','branches'],sys.argv[1:]):
 root=E.parse(path)
 got={(q.get('ref'),q.get('pin')):n.get('name').lstrip('/') for n in root.findall('./nets/net') for q in n.findall('node')}
 expected={(q['reference'],q['pin']):q['actual_PCB_net'] for q in csv.DictReader(open(H/'m2-a25-power-pins.csv')) if q['sheet']==page and q['actual_PCB_net']}
 missing={k:(v,got.get(k)) for k,v in expected.items() if got.get(k)!=v}
 assert not missing,missing
 results[page]={'physical_assigned_pins':len(expected),'matched':len(expected),'mismatch':0}
assert len(results)==2
print(json.dumps(results,indent=2))
