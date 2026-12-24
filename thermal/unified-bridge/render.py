from pathlib import Path
import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
H=Path(__file__).resolve().parent
a=np.load(H/'maps.npz');prior=np.load(H.parent/'tray-heatspread/maps.npz')
f=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
fig,axs=plt.subplots(1,3,figsize=(12.6,4.5),layout='constrained')
for ax,v,title in zip(axs,[prior['nominal_cold_pcm_copper_only'],a['nominal_cold_pcm_copper_only_主板'],a['nominal_cold_pcm_copper_gel_主板']],['旧三独立桥','新一体铜框','新铜框＋PCB凝胶台（候选）']):
 im=ax.imshow(v,extent=(-64,64,64,-64),cmap='inferno',vmin=20,vmax=115)
 ax.set_title(title+'\n'+f'PCB max {np.nanmax(v):.1f} °C',fontproperties=f);ax.set(xlabel='mm',ylabel='mm')
fig.colorbar(im,ax=axs,label='°C',shrink=.72);fig.suptitle('CPU 30W · 12 × 8W SSD · 顶盖10°C · 冷态相变片仿真',fontproperties=f)
fig.savefig(H/'comparison.png',dpi=170)
