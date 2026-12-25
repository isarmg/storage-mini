"""Independent exact native XBF assembly readback."""
from pathlib import Path
import argparse,json,hashlib
from dock_g4_tangent_15mm_40rows import parent,read_native,verify
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('native',type=Path);ap.add_argument('layout',type=Path);ap.add_argument('out',type=Path);ap.add_argument('--parent-step',type=Path);a=ap.parse_args();d=json.loads(a.layout.read_text());r=verify(read_native(a.native),parent(a.parent_step),d['accepted'],d['blocked']);r['native_xbf_sha256']=hashlib.sha256(a.native.read_bytes()).hexdigest();a.out.write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k not in ('unchanged_device_components','blocked_candidates')},flush=True)
