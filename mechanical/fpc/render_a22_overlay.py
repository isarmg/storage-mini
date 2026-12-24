"""Orthographic transparent same-layer overlay from reopened STEP."""
from pathlib import Path
import cadquery as cq,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch
from PIL import Image,ImageDraw
from matplotlib.font_manager import FontProperties
H=Path(__file__).resolve().parent
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
A=cq.Assembly.importStep(str(H/'A22-122-VC-three-bridge-stack.step'))
ink='#173744'
fig,ax=plt.subplots(figsize=(10,10.5),facecolor='#f1f4f6')
faces=[]
for name,a in A.objects.items():
    if a.obj is None:continue
    if not (name in ('P7_open_section','VC_nominal_3','carrier_3','data_FPC_3') or name.startswith('copper_independent_bridge_') or name.startswith('L3_')):continue
    if '_bottom_component_envelope' in name:continue # hidden only in overlay; upper and card make thermal plate visible.
    q=a.obj.moved(a.loc);vs,ts=q.tessellate(.12,.18);v=np.array([[p.x,p.y,p.z] for p in vs])
    color=a.color.toTuple()[:3] if a.color else (.5,.5,.5);alpha=1
    if name=='P7_open_section':color=(.73,.77,.81)
    elif name=='VC_nominal_3':color=(.97,.62,.28)
    elif name.startswith('copper_independent_bridge_'):color=(.82,.27,.09)
    elif name=='carrier_3':color=(.09,.43,.27);alpha=.38
    elif '_module_PCB' in name:color=(.08,.27,.48);alpha=.23
    elif '_top_component_envelope' in name:color=(.10,.19,.30);alpha=.13
    elif 'unpopulated_pad' in name:color=(.92,.72,.29)
    elif name=='data_FPC_3':color=(.84,.18,.28)
    polygons=[]
    for t in ts:
        p=v[list(t)];n=np.cross(p[1]-p[0],p[2]-p[0])
        if np.linalg.norm(n)==0 or n[2]/np.linalg.norm(n)<.05:continue
        polygons.append(p[:,:2])
    if polygons:faces.append((float(v[:,2].max()),polygons,color,alpha,name))
faces.sort(key=lambda a:a[0])

N=2400
canvas=Image.new('RGBA',(N,N),(0,0,0,0))
for _,polygons,color,alpha,name in faces:
    mask=Image.new('L',(N,N),0);draw=ImageDraw.Draw(mask)
    for p in polygons:
        draw.polygon([((float(x)+75)*N/150,(float(y)+75)*N/150) for x,y in p],fill=round(alpha*255))
    layer=Image.new('RGBA',(N,N),tuple(round(c*255) for c in color)+(0,));layer.putalpha(mask)
    canvas=Image.alpha_composite(canvas,layer)
ax.imshow(canvas,extent=(-75,75,75,-75),interpolation='bilinear')
ax.set(xlim=(-75,75),ylim=(75,-75));ax.set_aspect('equal');ax.set_axis_off()
ax.set_title('102×36 mm G4顶贴前板 · 独立桥与2mm VC',fontproperties=font,fontsize=24,pad=14,color=ink)
for i,x in enumerate((-36.75,-12.25,12.25,36.75),1):
    ax.text(x,5,f'SSD {i}',fontsize=14,weight='medium',color=ink,ha='center',va='center')
ax.text(0,59,'后侧铜桥',fontproperties=font,color='white',fontsize=11,ha='center',va='center')
ax.annotate('下方2mm均热板\n尾柱为VC表面安装',xy=(12.25,33),xytext=(4,65),fontproperties=font,fontsize=13,color=ink,ha='center',arrowprops=dict(arrowstyle='->',color='#91470d',lw=1.5),bbox=dict(fc='#fff4dd',ec='#d49b59',boxstyle='round,pad=.4'))
ax.text(0,-69,'前短PCB与SSD半透明；实际STEP同层，不改变Z位置',fontproperties=font,fontsize=12,color=ink,ha='center')
ax.text(0,72,'底板Z42–44；顶层PCB Z44.2–45.0；三独立铜桥Z30–48',fontproperties=font,fontsize=10,color=ink,ha='center')
fig.savefig(H/'A22-same-layer-overlay.png',dpi=170,bbox_inches='tight',facecolor=fig.get_facecolor())
