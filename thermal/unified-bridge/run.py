"""Steady screening from the actual native copper-frame face projections."""
from pathlib import Path
import numpy as np,json,sys,importlib.util
from matplotlib.path import Path as P
H=Path(__file__).resolve().parent;R=H.parents[1];M=R/'mechanical/fpc/unified-bridge'
sys.path.insert(0,str(H.parent))
from sm128_10C_fvm import run
spec=importlib.util.spec_from_file_location('prior',H.parent/'tray-heatspread/run.py');prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
def frames(dx):
 step=.25;N=int(128/step);g=np.arange(-64+step/2,64,step);X,Y=np.meshgrid(g,g);p=np.c_[X.ravel(),Y.ravel()];n=int(dx/step)
 out=[]
 for i in (1,2,3):
  d=json.loads((M/f'frame-{i}-projection.json').read_text());m=np.zeros(len(p),bool)
  for q in d['polygons']:
   a=P(q['outer']).contains_points(p)
   for h in q['holes']:a&=~P(h).contains_points(p)
   m|=a
  a=m.reshape(N//n,n,N//n,n).mean(axis=(1,3));assert abs(a.sum()*dx*dx-d['area_mm2'])<15
  out.append(a)
 return out
def main():
 res=[];pics={}
 for dx,prof,mode in [(2,'nominal_cold_pcm','copper_only'),(2,'nominal_cold_pcm','copper_gel'),(2,'activated_pcm','copper_gel'),(1,'nominal_cold_pcm','copper_only'),(1,'nominal_cold_pcm','copper_gel'),(1,'activated_pcm','copper_gel')]:
  s,c=prior.maps(dx)
  q,a=run(dx,prof,30,ssd=8.,pad_override=390,cpu_pcm_count=2,cpu_pcm_areal=3.2258e-5,gel_mm=1.,gel_k=3.5,placement_override=prior.P,extra_wire_loss_W=122.089-120.32375192676037,pcb_spread=s,pcb_copper_contact=c if mode=='copper_gel' else None,unified_frame_fractions=frames(dx))
  q['mode']=mode;res.append(q);print(dx,prof,mode,'PCBmax',q['mainboard']['max_C'],'U56',q['chip_package_C']['U56'],'CPU',q['cpu_case_C'],'battery',q['battery']['max_C'],'VC',q['vc'],'frame',q['unified_frame_actual_grid_areas_mm2'],flush=True)
  if dx==1:
   for k,v in a.items():pics[prof+'_'+mode+'_'+k]=v
 (H/'results.json').write_text(json.dumps(dict(assumptions='Actual native planar copper frame projected geometry, 2 face PCM contacts per bay, 3.8mm solid copper, 10C fixed lid, 183.339W total; PCB additional gel copper bosses not CAD-qualified; screen only',profiles=res),indent=2)+'\n')
 np.savez_compressed(H/'maps.npz',**pics)
if __name__=='__main__':main()
