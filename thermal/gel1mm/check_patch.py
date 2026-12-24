from pathlib import Path
import json,sys,hashlib,numpy as np
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent));from sm128_10C_fvm import run
for row in (H/'SHA256SUMS').read_text().splitlines():
 digest,name=row.split(None,1);assert hashlib.sha256((H/name.strip()).read_bytes()).hexdigest()==digest
P=json.loads((H/'a27-placement.json').read_text());out=[]
for prof in ('nominal_cold_pcm','activated_pcm'):
 q,a=run(2,prof,30,ssd=8.,pad_override=390,cpu_pcm_count=2,cpu_pcm_areal=3.2258e-5,gel_mm=1.,gel_k=3.5,placement_override=P,extra_wire_loss_W=122.089-120.32375192676037,pcb_patch=True);out.append(q);print(prof,'PCBmax',q['mainboard']['max_C'],'battery',q['battery']['max_C'],'CPU',q['cpu_case_C'],'area',q['pcb_patch_nominal_area_mm2'],'local',q['pcb_patch_regions'],flush=True)
(H/'patch-result.json').write_text(json.dumps({'status':'proposed nonqualified PCB-area insulated gel patch, not actual PCB exposed copper or creepage verified','profiles':out},indent=2)+'\n')
