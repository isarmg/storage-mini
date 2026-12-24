"""Render actual reopened partial A26 STEP, preserving true CAD dimensions."""
from pathlib import Path
import cadquery as cq,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
H=Path(__file__).resolve().parent
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
a=cq.Assembly.importStep(str(H/'A26-front-power-corridors-partial.step'))
parts=[]
for n,z in a.objects.items():
 if z.obj is None or n=='P7_open_section':continue
 q=z.obj.moved(z.loc);v,tr=q.tessellate(.15,.2);v=np.array([[p.x,p.y,p.z] for p in v]);t=v[np.asarray(tr,dtype=int)]
 c=z.color.toTuple()[:3] if z.color else (.4,.4,.4);alpha=.25 if n.startswith('VC_nominal') else 1
 if n.startswith('power_vertical_and_bends'):c=(.53,.15,.73)
 parts.append((n,t,c,alpha))
def view(ax,el,az):
 for n,t,c,a in parts:
  ax.add_collection3d(Poly3DCollection(t,facecolors=c,alpha=a,edgecolors='none',antialiaseds=False,zsort='average'))
 ax.set(xlim=(-63,63),ylim=(-66,62),zlim=(22,49));ax.set_box_aspect((126,128,27));ax.view_init(el,az);ax.set_axis_off()
fig=plt.figure(figsize=(14,6.5),facecolor='#f5f7f8');ink='#183746'
for i,(e,z,title) in enumerate([(22,-70,'实际局部装配'),(2,-90,'前侧三条紫色功率柔板竖段')]):
 ax=fig.add_axes([.01+i*.5,.15,.49,.70],projection='3d',proj_type='ortho');view(ax,e,z);fig.text(.25+i*.5,.82,title,fontproperties=font,ha='center',fontsize=18,color=ink)
fig.text(.5,.94,'A26 · 独立12V接口与前侧功率柔板竖段',fontproperties=font,fontsize=25,ha='center',color=ink)
fig.text(.5,.09,'紫色 = 4×0.2mm独立功率竖段；橙蓝红 = 原三条高速数据FPC；铜色均热板半透明。',fontproperties=font,fontsize=13,ha='center',color=ink)
fig.text(.5,.04,'只验证竖直段、R1.5弯折及主板端母座名义占位，水平端部过渡、线束与连接器过渡未完成。',fontproperties=font,fontsize=12,ha='center',color=ink)
fig.savefig(H/'A26-front-power-corridors.png',dpi=170,facecolor=fig.get_facecolor())
