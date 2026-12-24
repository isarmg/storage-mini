from pathlib import Path
import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as Poly
from matplotlib.patches import PathPatch,Rectangle
H=Path(__file__).resolve().parent; R=H.parents[1]
g=json.loads((R/'electrical/mainboard/tray-heatspread-geometry.json').read_text())
p=json.loads((H.parent/'gel1mm/a27-placement.json').read_text())
fig,axs=plt.subplots(1,3,figsize=(13,4.8),layout='constrained')
def shape(o,holes):
 verts=[];codes=[]
 for q in [o]+holes:
  q=np.array(q);verts.extend(np.vstack([q,q[0]]));codes.extend([Poly.MOVETO]+[Poly.LINETO]*(len(q)-1)+[Poly.CLOSEPOLY])
 return Poly(verts,codes)
for ax,(ref,x,y,i) in zip(axs,[('U27',-39,-37.7,1),('U28',39,-32,2),('U56',38,-48.75,3)]):
 ax.set_facecolor('#14362e')
 for z in g['zones']:
  if z['layer']!='F.Cu':continue
  color='#d5a22e' if z['net']=='TRAY12_SRC' else '#d98047'
  for q in z['polygons']:ax.add_patch(PathPatch(shape(q['outer'],q['holes']),fc=color,ec='#f3d4a4',lw=.35,alpha=.9))
 for c in p['components']:
  if c['side']!='F' or abs(c['x']-x)>13 or abs(c['y']-y)>11:continue
  ax.add_patch(Rectangle((c['x']-c['w']/2,c['y']-c['d']/2),c['w'],c['d'],fc='#252b30',ec='#b7c4c1',lw=.45,zorder=3))
  if c['ref']==ref:ax.text(c['x'],c['y'],c['ref'],color='white',ha='center',va='center',fontsize=7,zorder=5)
 # Actual new via positions from verified source.
 import importlib.util,ast
 src=ast.parse((R/'electrical/mainboard/tray_heatspread.py').read_text())
 v=next(ast.literal_eval(n.value) for n in src.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='VIAS' for t in n.targets))
 for net,vx,vy in v:
  if abs(vx-x)<9 and abs(vy-y)<8:ax.add_patch(plt.Circle((vx,vy),.3,color='#f7f2e6',ec='#4b3420',lw=.6,zorder=4))
 ax.set(xlim=(x-10,x+10),ylim=(y+8,y-8),aspect='equal',title=ref+'  |  '+f'TRAY{i}');ax.set_xlabel('mm');ax.grid(False)
fig.suptitle('Actual native PCB fill · input (gold) / output (orange) · tented vias (white)',fontsize=12)
fig.savefig(H/'copper-regions.png',dpi=180);plt.close(fig)
j=json.loads((H/'results.json').read_text())
a=np.load(H/'maps.npz');keys=['nominal_cold_pcm_copper_only','nominal_cold_pcm_copper_gel','activated_pcm_copper_gel']
fig,axs=plt.subplots(1,3,figsize=(12,4.5),layout='constrained')
for ax,key,title in zip(axs,keys,['Copper only','Copper + 1 mm gel','Copper + gel + low-R PCM']):
 v=a[key];im=ax.imshow(v,extent=(-64,64,64,-64),cmap='inferno',vmin=25,vmax=110)
 ax.set_title(f'{title}\nPCB max {np.nanmax(v):.1f}°C');ax.set(xlabel='mm',ylabel='mm')
fig.colorbar(im,ax=axs,label='°C',shrink=.72);fig.suptitle('30 W CPU · 12 × 8 W SSD · 10°C lid | simulation, not measured')
fig.savefig(H/'thermal-comparison.png',dpi=180)
