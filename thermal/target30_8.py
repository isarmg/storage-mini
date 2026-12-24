"""Current design point, 30W CPU and 12x8W SSDs, 10C top, copper+PCM and bridge PCM."""
from pathlib import Path
import json,math,numpy as np
from sm128_10C_fvm import run,PW
H=Path(__file__).resolve().parent;Pstage=(4*8+4*.045*(8/3.135)**2)/.92
p=[]
for v in (12,11.4):
    currents=[(v-math.sqrt(v*v-4*x['assumed_series_ohm']*Pstage))/(2*x['assumed_series_ohm']) for x in PW['supply_power_screen'][0]['layers']]
    p.append(dict(source_voltage_V=v,per_layer_buck_input_W=Pstage,each_current_A=currents,total_current_A=sum(currents),source_W=v*sum(currents),per_layer_raw_SSD_W=32))
res=[]
for dx,profile,pcm_r in [(2,'nominal_cold_pcm',3.2258e-5),(1,'nominal_cold_pcm',3.2258e-5),(2,'nominal_cold_pcm',1.5e-4),(2,'activated_pcm',3.2258e-5),(2,'activated_pcm',1.5e-4),(2,'weak_contacts',1.5e-4),(2,'strong_contacts',3.2258e-5)]:
 q,m=run(dx,profile,30,ssd=8.,pad_override=390,cpu_pcm_count=2,cpu_pcm_areal=pcm_r)
 q.update(cpu_pcm_count=2,cpu_pcm_areal_m2K_W=pcm_r,copper_plate_nominal_thickness_mm=3.0)
 res.append(q);print(dx,profile,pcm_r,'CPU',q['cpu_case_C'],'SSD',[max(x['controller']['max_C'] for x in y) for y in q['ssd']],'battery',q['battery']['max_C'],'lid',q['lid_heat_W'],'total',q['total_heat_W'],'PCB',q['mainboard']['max_C'],flush=True)
 if dx==1:np.savez_compressed(H/'target30-8-map.npz',**m)
(H/'target30-8-results.json').write_text(json.dumps({'baseline':'7349392d3d7e731a17f5cec6c48876f76dddadfe','user_current_design':{'CPU_W':30,'SSD_each_W':8,'SSD_count':12,'lid_C':10},'storage_power_screen':p,'profiles':res},indent=2)+'\n')
