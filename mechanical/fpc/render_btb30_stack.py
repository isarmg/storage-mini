"""Render the exact reopened STEP solids, no substitute geometry."""
from pathlib import Path
import cadquery as cq, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.font_manager import FontProperties
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
H=Path(__file__).resolve().parent
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
A=cq.Assembly.importStep(str(H/'BTB30-122-VC-three-bridge-stack.step'))
parts=[]
for n,a in A.objects.items():
    if a.obj is None:continue
    q=a.obj.moved(a.loc)
    vs,ts=q.tessellate(.13,.18)
    v=np.asarray([[p.x,p.y,p.z] for p in vs]);tri=np.asarray(ts,dtype=int)
    color=a.color.toTuple()[:3] if a.color else (.5,.5,.5)
    if n.startswith('copper_independent_bridge_'):color=(.83,.30,.10)
    if n.startswith('VC_nominal'):color=(.77,.55,.26)
    if n.startswith('P7_open_section'):color=(.75,.79,.83)
    if n.startswith('carrier_'):color=(.10,.43,.28)
    if '_module_PCB' in n:color=(.10,.25,.43)
    if '_top_component_envelope' in n or '_bottom_component_envelope' in n:color=(.19,.25,.31)
    if 'selected_DS' in n:color=(.17,.62,.34)
    if 'unpopulated_pad' in n:color=(.87,.69,.30)
    if n.startswith('data_FPC_'):color=[(.92,.58,.10),(.16,.52,.91),(.83,.17,.27)][int(n[-1])-1]
    parts.append((n,v,tri,color))
def rgb(c):return tuple(np.clip(c,0,1))
# Actual top surface triangulation projected and painter-sorted by height.
# Include only upper carrier, its SSDs/components, all external bridges and
# sectioned shell; the other two layer variants are shown separately in assembly.
fig,ax=plt.subplots(figsize=(10.2,10.5),facecolor='#f2f5f7')
alltri=[];cols=[]
for n,v,idx,c in parts:
    if not (n=='P7_open_section' or n.startswith('copper_independent_bridge_') or n=='carrier_3' or n.startswith('L3_') or n=='data_FPC_3'):continue
    for t in idx:
        p=v[t];normal=np.cross(p[1]-p[0],p[2]-p[0]);mag=np.linalg.norm(normal)
        if not mag or abs(normal[2]/mag)<.03:continue
        alltri.append((float(p[:,2].mean()),p[:,:2]))
        shade=.92+.08*abs(normal[2]/mag)
        cols.append(rgb(np.asarray(c)*shade))
o=np.argsort([v[0] for v in alltri])
ax.add_collection(PolyCollection([alltri[i][1] for i in o],facecolors=[cols[i] for i in o],edgecolors='none',antialiaseds=False))
ax.set_xlim(-76,76);ax.set_ylim(75,-76);ax.set_aspect('equal');ax.set_axis_off()
ink='#173744'
def text(x,y,s,**kw):ax.text(x,y,s,fontproperties=font,color=ink,ha=kw.pop('ha','center'),va=kw.pop('va','center'),**kw)
ax.set_title('主机内俯视 · 102×36 mm G4顶贴前盘板 · 三独立铜桥',fontproperties=font,fontsize=24,pad=14,color=ink)
for i,x in enumerate((-36.75,-12.25,12.25,36.75),1):
    ax.text(x,7,f'SSD {i}\n22 × 80',color='white',fontsize=12,ha='center',va='center',weight='medium')
for x,label in [(-30,'左层位'),(0,'中层位'),(30,'右层实装')]:
    text(x,-67.8,label,fontsize=11)
    ax.annotate('',xy=(x,-55.5),xytext=(x,-64),arrowprops=dict(arrowstyle='->',color='#43715a',lw=1.4))
ax.text(0,59,'三独立铜桥',fontproperties=font,color='white',fontsize=11,ha='center',va='center')
text(0,68,'相同盘板三种选配：每层仅装一个BTB；顶层为右位。',fontsize=12)
text(0,73,'真实STEP读回 · 壳体剖开 · SSD为标准外形及名义元件包络',fontsize=10)
fig.savefig(H/'BTB30-assembled-top.png',dpi=170,bbox_inches='tight',facecolor=fig.get_facecolor())
plt.close(fig)
def render3(ax,view,detail=False):
    faces=[];rgba=[]
    for n,v,idx,c in parts:
        if n=='P7_open_section':continue
        if detail and ('_top_component_envelope' in n or '_bottom_component_envelope' in n or 'unpopulated_pad' in n):continue
        triangles=v[idx]
        normal=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
        lens=np.linalg.norm(normal,axis=1);norm=normal/np.maximum(lens[:,None],1e-12)
        shade=.68+.32*np.abs(norm@np.array([-.32,-.38,.868]))
        color=np.minimum(np.asarray(c)[None,:]*shade[:,None],1)
        a=.45 if n.startswith('VC_nominal') else 1
        faces.extend(triangles)
        rgba.extend(np.column_stack((color,np.full(len(color),a))))
    ax.add_collection3d(Poly3DCollection(faces,facecolors=rgba,edgecolors='none',antialiaseds=False,zsort='average'))
    ax.set(xlim=(-65,65),ylim=(-65,65),zlim=(22,49));ax.set_box_aspect((130,130,33));ax.view_init(*view);ax.set_axis_off()
fig=plt.figure(figsize=(14,6.5),facecolor='#f2f5f7')
for i,(view,title,detail) in enumerate([((25,-70),'三层装配 · 去壳展示',False),((8,-90),'三路柔板 · 隐藏SSD元件包络',True)],1):
    ax=fig.add_axes([.01+.50*(i-1),.12,.48,.72],projection='3d',proj_type='ortho');render3(ax,view,detail)
    fig.text(.25+.5*(i-1),.825,title,fontproperties=font,fontsize=16,ha='center',color=ink)
fig.text(.5,.94,'三层4盘 · 三独立铜桥 · 三片2mm均热板',fontproperties=font,fontsize=25,ha='center',color=ink)
fig.text(.5,.10,'左、中、右柔板分别自Z32、38、44层连接主板J1、J8、J2；橙/蓝/红对应各层。均热板半透明。',fontproperties=font,fontsize=11,ha='center',color=ink)
fig.text(.5,.05,'实际STEP名义模型，不代表量产公差、实际SSD器件型号、柔板阻抗或均热板制造验证。',fontproperties=font,fontsize=10,ha='center',color=ink)
fig.savefig(H/'BTB30-assembled-3d.png',dpi=160,facecolor=fig.get_facecolor())
