from pathlib import Path
import cadquery as cq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
H=Path(__file__).resolve().parent
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
parts=cq.importers.importStep(str(H/'A6-three-layer-stack.step')).solids().vals()
assert len(parts)==7
fig=plt.figure(figsize=(12,6),facecolor='#f2f4f6')
for i,view in enumerate([(35,-55),(21,33)],1):
 ax=fig.add_subplot(1,2,i,projection='3d',proj_type='ortho')
 for j,s in enumerate(parts):
    if i==1 and 3<=j<6:continue
    verts,tri=s.tessellate(.12,.13);vv=[(v.x,v.y,v.z) for v in verts]
    color='#258a62' if j<3 else '#c89146' if j<6 else '#ba682d'
    alpha=.88 if j<3 else .32 if j<6 else 1
    mesh=Poly3DCollection([[vv[k] for k in t] for t in tri],facecolor=color,edgecolor='none',alpha=alpha)
    ax.add_collection3d(mesh)
 ax.set(xlim=(-64,64),ylim=(-64,64),zlim=(28,50));ax.set_box_aspect((128,128,40));ax.view_init(*view);ax.set_axis_off()
 ax.set_title('三层 PCB · 四盘 / 层（隐藏均热板）' if i==1 else '三块 2 mm 均热板包络 · 板外铜桥',fontsize=14,pad=4,fontproperties=font)
fig.subplots_adjust(left=.01,right=.99,bottom=.02,top=.96,wspace=0)
fig.savefig(H/'A6-three-layer-stack.png',dpi=160,bbox_inches='tight',facecolor=fig.get_facecolor())
