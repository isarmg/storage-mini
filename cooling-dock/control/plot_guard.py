"""Plot synthetic transient outputs; requires matplotlib, not firmware."""
from pathlib import Path
import csv,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import rcParams, font_manager
from tempfile import TemporaryDirectory
from fontTools.ttLib import TTCollection
from math import nan
fonts=TemporaryDirectory()
ttc=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
if ttc.exists():
    sc=Path(fonts.name)/'NotoCJKSC.otf'
    TTCollection(ttc).fonts[2].save(sc)
    font_manager.fontManager.addfont(str(sc))
rcParams['font.sans-serif']=['Noto Sans CJK SC','DejaVu Sans']
rcParams['axes.unicode_minus']=False
p=Path(sys.argv[1]);dst=Path(sys.argv[2])
with p.open() as f: rows=list(csv.DictReader(f))
fig,axs=plt.subplots(1,2,figsize=(13,5.5),sharey=True)
for ax,key,title in zip(axs,['slow_bounded_rise','sudden_humidity_step'],['缓慢湿度升高（限定假设）','突发湿气（超出限定条件）']):
    a=[r for r in rows if r['case']==key and 280<=int(r['time_s'])<=600]
    x=[int(r['time_s'])-320 for r in a]
    def v(k):return [float(r[k]) if r[k] else nan for r in a]
    ax.plot(x,v('real_dew_c'),color='#de8048',lw=2,label='实际露点（模拟）')
    ax.plot(x,v('real_surface_c'),color='#266ca5',lw=2.3,label='最低冷面（模拟）')
    ax.plot(x,v('screened_setpoint_c'),color='#4c956c',lw=1.5,ls='--',label='设定温度下限')
    ax.fill_between(x,0,28,where=[r['permit']=='False' for r in a],color='#e8ecee',alpha=.8,label='制冷许可撤销')
    ax.fill_between(x,v('real_dew_c'),v('real_surface_c'),where=[float(r['real_dew_c'])>float(r['real_surface_c']) for r in a],color='#cc4b4b',alpha=.25,label='凝露风险')
    ax.axvline(0,color='#999999',ls=':',lw=1);ax.grid(alpha=.18)
    ax.set(title=title,xlabel='距湿度变化开始（秒）',ylim=(0,28))
axs[0].set_ylabel('温度（°C）')
handles,labels=axs[1].get_legend_handles_labels()
fig.legend(handles,labels,loc='lower center',ncol=5,frameon=False,bbox_to_anchor=(.5,.035))
fig.suptitle('Storage Mini 制冷底座 · 露点联锁瞬态筛查',fontsize=16,fontweight='bold')
fig.text(.5,.005,'合成工况；没有实测压缩机、传感器或密封系统。断电后仍可能凝露。',ha='center',fontsize=10)
fig.tight_layout(rect=[0,.12,1,.90]);fig.savefig(dst,dpi=180,bbox_inches='tight',facecolor='white')
