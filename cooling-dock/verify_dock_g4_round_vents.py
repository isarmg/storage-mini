"""Independent actual STEP geometry and full 2586-hole audit; native cylinder face areas vs exact reference intersection."""
from pathlib import Path
import argparse,hashlib,json
import cadquery as cq
from dock_full_face import bounds
from dock_g4_round_vents import PARENT,cut_reference,audit

def load(path):
 a=cq.Assembly.importStep(str(path));return {n:o.obj.moved(o.loc) for n,o in a.objects.items() if o.obj is not None}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('step',type=Path);ap.add_argument('layout',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();p=load(a.step);old=load(PARENT);d=json.loads(a.layout.read_text());ss=[s for g in p.values() for s in g.Solids()];assert len(ss)==111 and all(s.isValid() for s in ss);b=bounds(cq.Compound.makeCompound(ss));assert max(abs(x-y) for x,y in zip(b,[0,0,0,200,200,100]))<1e-5;print('actual STEP readback valid',len(ss),flush=True)
 r=audit(p,old,cut_reference(),d['accepted'],d['blocked']);r.update(step_sha256=hashlib.sha256(a.step.read_bytes()).hexdigest(),solids=len(ss),bounds_mm=b,source_parent_sha256=hashlib.sha256(PARENT.read_bytes()).hexdigest());a.out.write_text(json.dumps(r,indent=2)+'\n');print({k:v for k,v in r.items() if k not in ('actual_holes','blocked_candidates','unchanged_old_names')},flush=True)
