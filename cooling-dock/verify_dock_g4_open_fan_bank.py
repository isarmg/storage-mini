"""Independent real STEP re-import comparison with exact prior XZ STEP."""
from pathlib import Path
import argparse,hashlib,json
from dock_g4_open_fan_bank import parent,read,verify
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('step',type=Path);ap.add_argument('report',type=Path);a=ap.parse_args();r=verify(read(a.step),parent());r['step_sha256']=hashlib.sha256(a.step.read_bytes()).hexdigest();a.report.write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k!='unchanged_retained_components'})
