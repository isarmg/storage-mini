"""Offline source-text audit of public coreboot Strix Birman Plus, NOT HX470 firmware."""
from pathlib import Path
import argparse, hashlib, itertools, json, re
p=argparse.ArgumentParser()
p.add_argument('--chipset',type=Path,required=True)
p.add_argument('--descriptors',type=Path,required=True)
p.add_argument('--kconfig',type=Path,required=True)
a=p.parse_args()
def get(path):
    data=path.read_bytes()
    return data.decode(),dict(sha256=hashlib.sha256(data).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest())
cs,ch=get(a.chipset);ds,dh=get(a.descriptors);kc,kh=get(a.kconfig)
assert (ch['git_blob_sha1'],dh['git_blob_sha1'],kh['git_blob_sha1'])==('648a7abe6ea77fe7f6bebc57e9ef1d8cf2645e20','bba9dd8d9ee4958a60debd44ea496d5391f5e67a','1115449044bfa430009e9e3c5a52ee176041e4ec')
ext=re.findall(r'device pci (\d+\.\d+) alias \w+ off ops amd_external_pcie_gpp_ops',cs)
usb4=re.findall(r'device pci (\d+\.\d+) alias usb4_pcie_bridge_\d+',cs)
assert len(ext)==12 and len(usb4)==2
assert 'TODO: Update for Strix' in cs
assert 'PCIe x8 slot to x4' in kc and '2 Lanes WWAN' in kc and '2 Lanes WLAN' in kc
# Read macro fields from the frozen source; interpret just the documented Kconfig subset.
macros={}
for name,body in re.findall(r'#define strix_(\w+)_dxio_descriptor\s*\{([\s\S]*?)\n\}',ds):
    macros[name]={k:v.strip() for k,v in re.findall(r'\.(\w+)\s*=\s*([^,\n]+),',body) if k in ('port_present','start_logical_lane','end_logical_lane','device_number','function_number','clk_req')}
assert set(macros)=={'mxm','ssd1','ssd0','wlan','wwan','gbe','sd'}
def evaluate(s,cfg):
    if s=='true':return True
    if s=='false':return False
    if re.fullmatch(r'\d+',s): return int(s)
    m=re.fullmatch(r'(!?)CONFIG\((\w+)\)',s)
    if m:return (not cfg[m[2]]) if m[1] else cfg[m[2]]
    m=re.fullmatch(r'CONFIG\((\w+)\)\s*\?\s*(\d+)\s*:\s*(\d+)',s)
    if m:return int(m[2] if cfg[m[1]] else m[3])
    raise ValueError(s)
rows=[]
for ev,ssd1,wwan,wlan in itertools.product((False,True),(False,True),('gbe','x2','disabled'),('sd','x2','disabled')):
    cfg={'ENABLE_EVAL_CARD':ev,'ENABLE_SSD1_BIRMANPLUS':ssd1,
         'ENABLE_GBE_BIRMANPLUS':wwan=='gbe','ENABLE_WWAN02_BIRMANPLUS':wwan=='x2','DISABLE_WWAN_GBE_BIRMANPLUS':wwan=='disabled',
         'ENABLE_SDCARD_BIRMANPLUS':wlan=='sd','ENABLE_WLAN02_BIRMANPLUS':wlan=='x2','DISABLE_WLAN_SD_BIRMANPLUS':wlan=='disabled'}
    included=dict(gbe=cfg['ENABLE_GBE_BIRMANPLUS'],sd=cfg['ENABLE_SDCARD_BIRMANPLUS'])
    ports=[]
    for n,m in macros.items():
        if not included.get(n,True) or not evaluate(m['port_present'],cfg): continue
        first=evaluate(m['start_logical_lane'],cfg);last=evaluate(m['end_logical_lane'],cfg)
        ports.append(dict(role=n,logical_lanes=list(range(first,last+1)),device_function=f"{int(m['device_number']):02}.{int(m['function_number'])}",clk_req=m['clk_req']))
    lanes=[lane for x in ports for lane in x['logical_lanes']]
    assert len(set(lanes))==len(lanes)
    assert len({x['device_function'] for x in ports})==len(ports)
    assert all(x['device_function'] in ext for x in ports)
    rows.append(dict(eval_card=ev,ssd1=ssd1,wwan=wwan,wlan=wlan,described_active_ports=len(ports),lane_count=len(lanes),ports=ports))
max_ports=max(x['described_active_ports'] for x in rows)
assert len(rows)==36 and max_ports==7
assert max(x['lane_count'] for x in rows)==16
print(json.dumps(dict(coreboot_revision='8f9087f8b85cdcbbe4ccb8ef02dddb0c0bc59210',sources={'chipset':ch,'descriptors':dh,'kconfig':kh},external_GPP_aliases=ext,usb4_bridge_aliases=usb4,represented_configurations=len(rows),maximum_described_active_ports=max_ports,maximum_described_lanes=max(x['lane_count'] for x in rows),max_port_rows=[x for x in rows if x['described_active_ports']==max_ports],all_rows=rows),indent=2))
