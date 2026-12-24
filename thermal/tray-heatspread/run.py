"""Thermal screen from the native filled copper polygons, not plan rectangles."""
from pathlib import Path
import numpy as np,json,sys,hashlib
from matplotlib.path import Path as Polygon
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(H.parent))
from sm128_10C_fvm import run
G=json.loads((R/'electrical/mainboard/tray-heatspread-geometry.json').read_text())
P=json.loads((H.parent/'gel1mm/a27-placement.json').read_text())
assert hashlib.sha256((R/'electrical/mainboard/SM128-mainboard.kicad_pcb').read_bytes()).hexdigest()==G['actual_pcb_sha256']
def maps(dx):
 step=.25;N=int(128/step);a=np.arange(-64+step/2,64,step);X,Y=np.meshgrid(a,a);pts=np.c_[X.ravel(),Y.ravel()]
 layer={l:np.zeros(X.size,bool) for l in ('F.Cu','In3.Cu','In5.Cu')}
 for z in G['zones']:
  for pg in z['polygons']:
   m=Polygon(np.array(pg['outer'])).contains_points(pts)
   for hole in pg['holes']:m&=~Polygon(np.array(hole)).contains_points(pts)
   layer[z['layer']]|=m
 f=layer['F.Cu'].reshape(X.shape).copy()
 # Exclude actual front component body and all connector envelopes with margin.
 # Empty exposed lands, soldermask reliability and mechanical copper bosses not yet qualified.
 for c in P['components']:
  if c['side']!='F':continue
  m=1.5 if c['ref'].startswith(('J','TP','H','MH')) else .7
  f &= ~((abs(X-c['x'])<=c['w']/2+m)&(abs(Y-c['y'])<=c['d']/2+m))
 for pad in G['exposed_front_land_boxes_mm']:
  x,y,w,h=pad['bbox_mm'];m=.5
  f &= ~((X>=x-m)&(X<=x+w+m)&(Y>=y-m)&(Y<=y+h+m))
 n=int(dx/step);assert N%n==0
 def avg(m):return np.asarray(m).reshape(N//n,n,N//n,n).mean(axis=(1,3))
 return sum(avg(v) for v in layer.values())*390*35e-6,avg(f)
def solve():
 results=[];pics={}
 for dx,profile,mode in [(2,'nominal_cold_pcm','baseline'),(2,'nominal_cold_pcm','copper_only'),(2,'nominal_cold_pcm','copper_gel'),(2,'activated_pcm','copper_gel'),(1,'nominal_cold_pcm','copper_only'),(1,'nominal_cold_pcm','copper_gel'),(1,'activated_pcm','copper_gel')]:
  s,c=maps(dx)
  q,a=run(dx,profile,30,ssd=8.,pad_override=390,cpu_pcm_count=2,cpu_pcm_areal=3.2258e-5,gel_mm=1.,gel_k=3.5,placement_override=P,extra_wire_loss_W=122.089-120.32375192676037,pcb_spread=s if mode!='baseline' else None,pcb_copper_contact=c if mode=='copper_gel' else None)
  q['mode']=mode;results.append(q);print(dx,profile,mode,q['mainboard'],q['chip_package_C']['U56'],q.get('copper_contact_candidate_area_mm2'),flush=True)
  if dx==1:pics[profile+'_'+mode]=a['主板']
 (H/'results.json').write_text(json.dumps(dict(source_pcb_sha256=G['actual_pcb_sha256'],assumptions='same 183.339W; 35 um copper assumed; gross added conductance upper bound; candidate insulating gel contact footprint excludes front component bodies and actual front mask-land bounding boxes +0.5mm; insulation manufacturing not qualified; no metal boss CAD',profiles=results),indent=2)+'\n')
 np.savez_compressed(H/'maps.npz',**pics)
if __name__=='__main__':solve()
