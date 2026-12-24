from pathlib import Path
import json,numpy as np,matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.colors import Normalize
from matplotlib.patches import Rectangle
H=Path(__file__).resolve().parent;f=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc');bg='#f5f7fa';ink='#182f47';D=json.loads((H/'target30-8-results.json').read_text());q=next(x for x in D['profiles'] if x['grid_mm']==1);m=np.load(H/'target30-8-map.npz');c=plt.get_cmap('inferno').copy();c.set_bad('#e6eaf0');norm=Normalize(10,100)
fig,axs=plt.subplots(2,4,figsize=(16,8.5),facecolor=bg,layout='constrained')
for i in range(3):
 for row,key,title in [(0,'VC'+str(i+1),'均热板'),(1,'SSD层'+str(i+1),'SSD层')]:
  a=axs[row,i];im=a.imshow(m[key],extent=(-64,64,64,-64),cmap=c,norm=norm,interpolation='nearest');a.set_title(f'{title}{i+1} · 最高 {np.nanmax(m[key]):.1f}°C',fontproperties=f,color=ink,fontsize=15);a.set_xticks([-60,0,60]);a.set_yticks([-60,0,60]);a.tick_params(labelsize=8)
a=axs[0,3];a.imshow(m['主板'],extent=(-64,64,64,-64),cmap=c,norm=norm,interpolation='nearest');a.add_patch(Rectangle((-21.55,-31.5),40,25,fill=False,edgecolor='#33d4ff',linewidth=2,linestyle='--'));a.text(-1.55,-19,'CPU',ha='center',va='center',color='#33d4ff',weight='bold');a.set_title(f'主板等效面 · 最高 {q["mainboard"]["max_C"]:.1f}°C',fontproperties=f,color=ink,fontsize=15);a.set_xticks([-60,0,60]);a.set_yticks([-60,0,60]);a.tick_params(labelsize=8)
a=axs[1,3];a.axis('off');a.text(.04,.96,f"CPU等效壳面\n{q['cpu_case_C']:.1f}°C\n\n电池最高等效温度\n{q['battery']['max_C']:.1f}°C\n\n固定10°C顶盖热负荷\n{q['lid_heat_W']:.1f} W\n\nCPU铜板+双薄相变片低阻态\n热桥相变片冷态假设\n非实测、未验证材料和接触压力。",va='top',fontproperties=f,color=ink,fontsize=14,linespacing=1.05)
cb=fig.colorbar(im,ax=axs[:,:3],orientation='horizontal',fraction=.04,pad=.025,extend='max');cb.set_label('等效温度 / °C',fontproperties=f);fig.suptitle('Storage Mini · 修正CPU铜板+相变片 · 顶盖 10°C · 30W+12×8W',fontproperties=f,fontsize=23,color=ink);fig.savefig(H/'target30-8-temperature-map.png',dpi=150,facecolor=bg);plt.close(fig)
