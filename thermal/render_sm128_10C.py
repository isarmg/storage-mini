from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.patches import Rectangle
from matplotlib.font_manager import FontProperties
H=Path(__file__).resolve().parent
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';font=FontProperties(fname=F)
plt.rcParams['axes.unicode_minus']=False
D=json.loads((H/'sm128-10C-results.json').read_text());q=next(g for g in D['profiles'] if g['grid_mm']==1)
mp=np.load(H/'sm128-10C-maps.npz');bg='#f5f7fa';ink='#182f47';cm=plt.get_cmap('inferno').copy();cm.set_bad('#e6eaf0')
fig,ax=plt.subplots(2,4,figsize=(16,8.6),facecolor=bg,layout='constrained');norm=Normalize(vmin=10,vmax=100)
for j in range(3):
 for i,key in [(0,f'VC{j+1}'),(1,f'SSD层{j+1}')]:
  a=ax[i,j];im=a.imshow(mp[key],extent=(-64,64,64,-64),cmap=cm,norm=norm,interpolation='nearest');name=f'均热板 {j+1}' if i==0 else f'硬盘第 {j+1} 层（等效）';a.set_title(f'{name} 最高 {np.nanmax(mp[key]):.1f}°C',fontproperties=font,color=ink,fontsize=14);a.set_xticks([-60,0,60]);a.set_yticks([-60,0,60]);a.tick_params(labelsize=8);a.set_xlabel('X / mm',fontsize=9);a.set_ylabel('Y / mm',fontsize=9)
  if i==1:
   for k,cx in enumerate([-36.75,-12.25,12.25,36.75],1):a.text(cx,43,str(k),ha='center',va='center',color='white',fontsize=10,weight='bold')
a=ax[0,3];a.imshow(mp['主板'],extent=(-64,64,64,-64),cmap=cm,norm=norm,interpolation='nearest');a.add_patch(Rectangle((-21.55,-31.5),40,25,fill=False,edgecolor='#2ae1ff',linewidth=1.8,linestyle='--'));a.text(-1.55,-19,'CPU',ha='center',va='center',color='#2ae1ff',weight='bold');a.set_title(f'主板等效面温 最高 {q["mainboard"]["max_C"]:.1f}°C',fontproperties=font,color=ink,fontsize=14);a.set_xticks([-60,0,60]);a.set_yticks([-60,0,60]);a.tick_params(labelsize=8);a.set_xlabel('X / mm',fontsize=9);a.set_ylabel('Y / mm',fontsize=9)
a=ax[1,3];a.axis('off');ss=[max(z['controller']['max_C'] for z in i) for i in q['ssd']];t=f"CPU外壳等效温度\n{q['cpu_case_C']:.1f}°C\n\n电池最高等效温度\n{q['battery']['max_C']:.1f}°C\n\n冷板负荷\n{q['lid_heat_W']:.1f} W / {q['total_heat_W']:.1f} W\n\n此为假设工况；超100°C\n表示存在高热阻风险，不是实测值。";a.text(.06,.96,t,color=ink,fontsize=15,fontproperties=font,va='top',linespacing=1.05)
cb=fig.colorbar(im,ax=ax[:,:3],orientation='horizontal',shrink=.92,fraction=.045,pad=.025,extend='max');cb.set_label('温度 / °C',fontproperties=font,fontsize=11)
fig.suptitle('Storage Mini · 顶盖恒温 10°C · 54W CPU + 12×7W SSD',fontproperties=font,fontsize=24,color=ink,weight='bold');fig.savefig(H/'sm128-10C-temperature-map.png',dpi=150,facecolor=bg);plt.close(fig)
# Scenario comparison: 2mm grid common across scenarios, no false precision.
ps=[q for q in D['profiles'] if q['grid_mm']==2 and q['CPU_W']==54 and q['profile']!='weak_contacts'];labels=['相变片未激活\n3mm垫','低热阻相变片\n3mm垫','强化界面\n高导热垫','未激活PCM\n铜垫','低热阻PCM\n铜垫']
# actual order nominal, activated, strong, nominal Cu, activated Cu.
assert len(ps)==len(labels)
fig,a=plt.subplots(figsize=(12,6.6),facecolor=bg,layout='constrained');a.set_facecolor('#ffffff');x=np.arange(len(ps));width=.22
for k,vals,c,lab in [(0,[q['cpu_case_C'] for q in ps],'#ed6a42','CPU外壳等效温度'),(1,[max(z['controller']['max_C'] for z in q['ssd'][0]) for q in ps],'#2962aa','底层SSD控制器等效热点'),(2,[q['battery']['max_C'] for q in ps],'#4a9a65','电池最高等效温度')]:
 bars=a.bar(x+(k-1)*width,vals,width,color=c,label=lab);a.bar_label(bars,fmt='%.1f',fontsize=10,padding=3)
a.axhline(85,color='#b64b39',linestyle='--',linewidth=1,label='CPU工程筛查85°C');a.axhline(45,color='#358852',linestyle=':',linewidth=1.5,label='电池工程筛查45°C');a.set_xticks(x,labels,fontproperties=font,fontsize=11);a.set_ylabel('等效温度 / °C',fontproperties=font,fontsize=12);a.set_ylim(0,max(q['cpu_case_C'] for q in ps)*1.18);a.grid(axis='y',alpha=.22);a.set_axisbelow(True);a.legend(prop=font,ncol=3,loc='upper center');a.set_title('不同接触热阻与CPU间隙材料的敏感性（54W满载，10°C顶盖）',fontproperties=font,fontsize=18,color=ink);fig.savefig(H/'sm128-10C-sensitivity.png',dpi=150,facecolor=bg);plt.close(fig)
