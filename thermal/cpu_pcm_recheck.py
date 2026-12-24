"""User correction: copper plate with phase-change sheet(s), no thick CPU pad.
Run same fixed BTB30 model with physically explicit CPU PCM interface count/state.
"""
import json
from pathlib import Path
import numpy as np
from sm128_10C_fvm import run
H=Path(__file__).resolve().parent
# Copper plate 3.1mm gap less assumed compressed bondline allowance. Two films
# conservatively model both plate interfaces unless one is bonded/integrated.
conditions=[(2,54,'nominal_cold_pcm',2,3.2258e-5),(1,54,'nominal_cold_pcm',2,3.2258e-5),(2,54,'nominal_cold_pcm',2,1.5e-4),(2,54,'activated_pcm',2,3.2258e-5),(2,54,'activated_pcm',2,1.5e-4),(2,54,'nominal_cold_pcm',1,3.2258e-5),(2,28,'nominal_cold_pcm',2,3.2258e-5),(2,28,'nominal_cold_pcm',2,1.5e-4)]
results=[]
for dx,load,bridge,m,rpp in conditions:
 q,maps=run(dx,bridge,load,pad_override=390,cpu_pcm_count=m,cpu_pcm_areal=rpp);q.update(cpu_pcm_count=m,cpu_pcm_areal_m2K_W=rpp,assumed_compressed_film_mm_each=.05,copper_plate_thickness_mm=3.1-.05*m)
 print(dx,load,bridge,m,rpp,'case',q['cpu_case_C'],'estimated_j',q['cpu_estimated_junction_C'],'battery',q['battery']['max_C'],'lid',q['lid_heat_W'],'ssd',[max(g['controller']['max_C'] for g in a) for a in q['ssd']],flush=True)
 results.append(q)
 if dx==1:np.savez_compressed(H/'cpu-pcm-map.npz',**maps)
(H/'cpu-pcm-results.json').write_text(json.dumps({'baseline':'7349392d3d7e731a17f5cec6c48876f76dddadfe','user_correction':'CPU copper and phase-change film; VC/bridge phase-change film; lid 10C','profiles':results},indent=2)+'\n')
