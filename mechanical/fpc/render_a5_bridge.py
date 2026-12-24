"""Two views of the exact A5 STEP solid, not a hand-drawn mock-up."""
from pathlib import Path
import cadquery as cq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
H=Path(__file__).resolve().parent
parts=cq.importers.importStep(str(H/'A5-local-bridge.step')).solids().vals()
assert len(parts)==9
fig=plt.figure(figsize=(12,6),facecolor='#f2f4f6')
for i,view in enumerate([(32,-62),(24,38)],1):
 ax=fig.add_subplot(1,2,i,projection='3d',proj_type='ortho')
 for j,s in enumerate(parts):
    verts,tri=s.tessellate(.12,.13)
    vv=[(v.x,v.y,v.z) for v in verts]
    color='#18845c' if j<2 else '#c98038' if j==2 else '#d7ac32'
    alpha=.72 if j<2 else 1
    mesh=Poly3DCollection([[vv[k] for k in t] for t in tri],facecolor=color,edgecolor='none',alpha=alpha)
    ax.add_collection3d(mesh)
 ax.set(xlim=(-64,64),ylim=(-64,64),zlim=(28,50))
 ax.set_box_aspect((128,128,35))
 ax.view_init(*view);ax.set_axis_off()
 ax.set_title('A5 硬盘板  |  122 × 122 mm' if i==1 else '贯通铜桥  |  16 × 9.5 × 15 mm',fontsize=13,pad=4,fontproperties=font)
fig.subplots_adjust(left=.01,right=.99,bottom=.02,top=.96,wspace=.0)
fig.savefig(H/'A5-local-bridge.png',dpi=160,bbox_inches='tight',facecolor=fig.get_facecolor())
