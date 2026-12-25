"""Independent native STEP verification of full-height round outlet and one-piece fan concept."""
from pathlib import Path
import argparse,hashlib,json
from dock_g4_full_height_outlet import parent,read,verify,PARENT_SHA
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('step',type=Path);ap.add_argument('layout',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();d=json.loads(a.layout.read_text());r=verify(read(a.step),parent(),d['left_preserved'],d['right_accepted'],d['right_blocked']);r.update(parent_step_sha256=PARENT_SHA,step_sha256=hashlib.sha256(a.step.read_bytes()).hexdigest());a.out.write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k not in ('unchanged_other_components','right_blocked_candidates')})
