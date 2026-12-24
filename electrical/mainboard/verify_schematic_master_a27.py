"""Independent KiCad CLI XML export compared with actual physical-pin CSV."""
import csv,json,sys,xml.etree.ElementTree as ET
from pathlib import Path
csvpath,xmlpath=map(Path,sys.argv[1:3])
with csvpath.open() as fd: rows=list(csv.DictReader(fd))
expected={(r['reference'],r['pin']):r['actual_PCB_net'] for r in rows if r['actual_PCB_net']}
allpins={(r['reference'],r['pin']) for r in rows}
actual={}
for net in ET.parse(xmlpath).getroot().findall('./nets/net'):
 name=net.attrib['name'].lstrip('/')
 if name.startswith('unconnected-'):continue
 for node in net.findall('node'):
  key=(node.attrib['ref'],node.attrib['pin'])
  if key in allpins:actual[key]=name
assert expected==actual,(set(expected.items())-set(actual.items()),set(actual.items())-set(expected.items()))
print(json.dumps({'physical_pins_all':len(allpins),'physical_assigned_pins':len(expected),'exact_native_XML_network_match':True,'unassigned_pins':len(allpins)-len(expected),'not_full_circuit_or_powerup_qualified':True},indent=2))
