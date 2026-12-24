from pathlib import Path
import json,sys,hashlib,numpy as np
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent));from sm128_10C_fvm import run
for row in (H/'SHA256SUMS').read_text().splitlines():
 digest,name=row.split(None,1);assert hashlib.sha256((H/name.strip()).read_bytes()).hexdigest()==digest
placement=json.loads((H/'a27-placement.json').read_text())
results=[]
for dx,prof,k,pcm in [(2,'nominal_cold_pcm',3.5,3.2258e-5),(1,'nominal_cold_pcm',3.5,3.2258e-5),(2,'nominal_cold_pcm',2.5,3.2258e-5),(2,'nominal_cold_pcm',4.0,3.2258e-5),(2,'activated_pcm',3.5,3.2258e-5)]:
 q,m=run(dx,prof,30,ssd=8.,pad_override=390,cpu_pcm_count=2,cpu_pcm_areal=pcm,gel_mm=1.,gel_k=k,placement_override=placement,extra_wire_loss_W=122.089-120.32375192676037);results.append(q);print(dx,prof,k,'cpu',q['cpu_case_C'],'pcb',q['mainboard'],'batt',q['battery'],'lid',q['lid_heat_W'],'max pkg',max(q['chip_package_C'].items(),key=lambda x:x[1]),'SSD',[max(a['controller']['max_C'] for a in l) for l in q['ssd']],flush=True)
 if dx==1:np.savez_compressed(H/'map.npz',**m)
(H/'result.json').write_text(json.dumps({'source_commit':'a9e30b413aea06e403e36c0f4a5fa0d8a6fc9429','current_cpu_W':30,'current_SSD_W_each':8,'gel_target_mm':1,'nominal_gel_k_W_mK':3.5,'extra_12V_common_plane_heat_W':122.089-120.32375192676037,'assumptions':'all accessible front packages have exactly 1mm nominal gel gap using unqualified stepped copper extension; connectors excluded; <1mm actual gap preserved and flagged','profiles':results},indent=2)+'\n')
