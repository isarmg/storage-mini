"""Plot actual readback board contours and CAD flex solids, not a product render."""
from pathlib import Path
import json, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Rectangle
from matplotlib import font_manager
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import cadquery as cq
import numpy as np
HERE=Path(__file__).resolve().parent;R=HERE.parents[1]
fnt='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
font_manager.fontManager.addfont(fnt)
plt.rcParams['font.family']=font_manager.FontProperties(fname=fnt).get_name()
plt.rcParams['axes.unicode_minus']=False
g=json.loads((R/'mechanical/geometry.json').read_text())
a=json.loads((R/'storage/pcb/m2-a2-geometry.json').read_text())
r=json.loads((HERE/'route-gate.json').read_text())
fig=plt.figure(figsize=(12,7.5),facecolor='#f7f9fa')
fig.suptitle('Storage Mini · M.2 A2 左前角排线出口实际几何验证',fontsize=19,fontweight='bold',y=.97)
gs=fig.add_gridspec(2,2,height_ratios=[1,1],wspace=.28,hspace=.32)
p=fig.add_subplot(gs[:,0])
def poly(ax,pts,color,edge=None,**kw):ax.add_patch(Polygon(pts,closed=True,facecolor=color,edgecolor=edge,**kw))
poly(p,g['inner'],'#e4e9ed','#758b99')
poly(p,a['A1']['outer'],'none','#b26b5c',linestyle='--',linewidth=1.3)
poly(p,a['A2']['outer'],'#bbd9c6','#28664e',linewidth=1.2)
for h in a['A2']['holes']:poly(p,h,'#f7f9fa','#617e71',linewidth=.5)
for i in g['m2']:
 x,y=i['center'];w,h=i['size'];p.add_patch(Rectangle((x-w/2,y-h/2),w,h,facecolor='#d6e7f3',edgecolor='#6b97b7',alpha=.6))
for ref,bb in a['A2_footprint_bbox'].items():
 if ref.startswith('J') and ref!='J10' and ref not in ('J1','J5'):continue
 if bb[1]>-49:continue
 p.add_patch(Rectangle((bb[0],bb[1]),bb[2]-bb[0],bb[3]-bb[1],facecolor='#829595',edgecolor='#49666a',alpha=.85))
p.add_patch(Rectangle((-35,r['rail_front_y_bounds_mm'][0]),70,2,facecolor='#b97735',edgecolor='#75471d'))
p.add_patch(Rectangle((-51,-59),14.5,3.8,facecolor='none',edgecolor='#8f49a5',linewidth=1.5,linestyle='--'))
p.add_patch(Rectangle((-50,-58.3-.075),12,.15,facecolor='#e6a21e',edgecolor='#ab6a09',linewidth=1.4))
p.add_patch(Rectangle((-50,-57.6-.075),12,.15,facecolor='#dc7615',edgecolor='#944009',linewidth=1.4))
p.annotate('J10：80 个目录尺寸焊盘\n未分配引脚 / DNP',(-44,-52.55),(-27,-47),arrowprops={'arrowstyle':'->','color':'#23475d'},fontsize=11,color='#23475d')
p.annotate('A2 新槽 / R0.5',(-47,-55.2),(-60,-65),arrowprops={'arrowstyle':'->'},fontsize=10)
p.annotate('两条铜热桥中央段不变',(0,-60.4),(0,-65),arrowprops={'arrowstyle':'->'},ha='center',fontsize=10)
p.set_xlim(-64,18);p.set_ylim(-44,-67);p.set_aspect('equal');p.set_title('俯视局部：真实 PCB 边框 + 外壳内轮廓',fontsize=13)
p.set_xlabel('X (mm)');p.set_ylabel('Y (mm)')
s=fig.add_subplot(gs[0,1])
# x=-44 section: show A1/A2 leading edges, and actual bend inner/outer
for z in (33,42):
 s.add_patch(Rectangle((-58.57,z),3.37,.8,facecolor='none',edgecolor='#ac5e4d',linestyle='--'))
 s.add_patch(Rectangle((-55.2,z),5.0,.8,facecolor='#338064',edgecolor='#165a41'))
for z in (30,39):
 s.add_patch(Rectangle((-59,z),3.8,3,facecolor='#e3c3ea',edgecolor='#9958ac',alpha=.5,linestyle='--'))
 s.add_patch(Rectangle((-55.2,z),5,3,facecolor='#aebfc6',edgecolor='#6b7c84'))
for top,rad,col in [(33.8,2,'#db7715'),(42.8,2.7,'#e6a21e')]:
 z=top+2+.075;zc=z-rad;y0=-55.6
 ang=np.linspace(0,math.pi/2,60)
 for off in (-.075,.075):s.plot(y0-(rad+off)*np.sin(ang),zc+(rad+off)*np.cos(ang),color=col,linewidth=2)
 s.plot([-50.95,y0],[z,z],color=col,linewidth=2)
 s.plot([y0-rad,y0-rad],[zc,29.8],color=col,linewidth=2)
 s.add_patch(Rectangle((-54.15,z+.075),3.2,.5,facecolor='#b07c33'))
 s.add_patch(Rectangle((-54.24,top),3.38,2,facecolor='#384b55',alpha=.9))
 s.annotate(f'R{rad:g}',(y0-rad*.65,zc+rad*.65),(y0-3.5,zc+rad*.95),fontsize=9,arrowprops={'arrowstyle':'-'})
s.axvline(-61.06,color='#6b8291',linewidth=1.2)
s.set_xlim(-62,-49);s.set_ylim(29,48);s.set_aspect('equal',adjustable='box');s.set_title('X=-44 mm 纵剖：双排线（名义）',fontsize=13)
s.set_xlabel('Y (mm)');s.set_ylabel('Z (mm)')
t=fig.add_subplot(gs[1,1]);t.axis('off')
rows=[('A1 原盘板干涉','3 处，实际布尔相交'),('A2 PCB / 铜桥 / 两柔板','0 交叠'),('上 / 下排线壳侧净空','0.579 / 1.199 mm'),('两柔板之间','0.550 mm'),('未定均热板须预留','14.5 × 3.8 mm 局部区域'),('尚未完成','主板两端整条柔板、阻抗与公差')]
for i,(lab,val) in enumerate(rows):
 y=.91-i*.153
 t.text(.02,y,lab,fontsize=10,color='#516574',va='top')
 t.text(.49,y,val,fontsize=10,color='#173d50',fontweight='bold',va='top')
fig.text(.04,.025,'绿色为实际 A2 盘板；虚线红为旧板；紫色为必须在均热板制造时预留的区域。柔板为可复算机械候选，不是已完成电气设计。',fontsize=10,color='#596b75')
fig.savefig(HERE/'A2-route-views.png',dpi=170,bbox_inches='tight');plt.close(fig)
# 3D actual STEP mesh: all 8 solids, not raster mockup.
part=cq.importers.importStep(str(HERE/'A2-local-flex.step')).solids().vals()
fig=plt.figure(figsize=(11,7.2),facecolor='#f3f6f7')
ax=fig.add_subplot(111,projection='3d')
clip=cq.Solid.makeBox(41,26,20,cq.Vector(-61,-64,29))
for i,b in enumerate(part):
 bb=b.BoundingBox();vol=b.Volume()
 b=b.intersect(clip)
 if not b.Solids():continue
 if vol>4000: col='#36876b';alpha=.25 # actual carrier
 elif bb.xlen>60:col='#ba7938';alpha=.83 # copper bar
 elif bb.xlen>15 and abs(bb.zlen-2)<.01:col='#344a55';alpha=.99
 elif bb.xlen>15 and bb.zlen<1:col='#b67d38';alpha=.94 # stiffener
 else:col='#ffb423' if bb.zmax>40 else '#dc7615';alpha=.99
 vs,fs=b.tessellate(.12);verts=[(v.x,v.y,v.z) for v in vs]
 coll=Poly3DCollection([[verts[i] for i in face] for face in fs],facecolors=col,edgecolors='none',alpha=alpha)
 ax.add_collection3d(coll)
ax.set_xlim(-61,-20);ax.set_ylim(-64,-38);ax.set_zlim(29,49);ax.set_box_aspect((41,26,20))
ax.view_init(elev=27,azim=-128);ax.set_xlabel('X');ax.set_ylabel('Y');ax.set_zlabel('Z')
ax.set_title('实际 STEP 读回 · 左前角双柔板及热桥局部',fontsize=16,pad=12)
fig.text(.06,.035,'绿色：实际盘板；铜色：70 × 2 mm 热桥候选；黄色/橙色：柔板机械候选；深灰：2 mm 插合包络（非原厂实体）。',fontsize=11,color='#45606d')
fig.savefig(HERE/'A2-route-step.png',dpi=160,bbox_inches='tight');plt.close(fig)
