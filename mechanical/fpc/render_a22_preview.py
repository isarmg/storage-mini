"""A18 forward-extended stepped U bridge, based on actual A22 PCB/slot readback.
Uses analytic G4 normal offsets, not fake overlap. Color layers distinguish plate/wing."""
from pathlib import Path
import json,sys,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Rectangle,Circle
from matplotlib.font_manager import FontProperties
H=Path(__file__).resolve().parent;R=H.parents[1]
sys.path.insert(0,str(R/'mac-enclosure-profiles/source'))
from print_models.g4 import selected_profile
P=selected_profile('mac-mini');g=json.load(open(R/'mechanical/geometry.json'));n=json.load(open(R/'storage/pcb/m2-a22-native-geometry.json'))
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
def profile(offset):
 sc=128/127;q=np.asarray(P.position(np.linspace(0,1,1025),offset/sc))*sc
 arr=[]
 for k in range(4):
  def rot(p):
   x,y=p.T;return np.array([(x,y),(y,-x),(-x,-y),(-y,x)][k]).T
  arr.extend((rot(q),rot(q[::-1,::-1])))
 return np.concatenate(arr).tolist()
def clip(p,axis,L,greater=True):
 out=[]
 for a,b in zip(p,p[1:]+p[:1]):
  ia=(a[axis]>=L) if greater else (a[axis]<=L);ib=(b[axis]>=L) if greater else (b[axis]<=L)
  if ia:out.append(a)
  if ia!=ib:
   t=(L-a[axis])/(b[axis]-a[axis]);out.append(tuple(a[i]+t*(b[i]-a[i]) for i in(0,1)))
 return out
fig,ax=plt.subplots(figsize=(10,10),facecolor='#edf2f6');ax.set_aspect('equal');ax.set(xlim=(-70,70),ylim=(70,-70));ax.axis('off')
def poly(p,c,ec=None,alpha=1):ax.add_patch(Polygon(p,closed=True,fc=c,ec=ec or c,lw=.8,alpha=alpha))
poly(g['outer'],'#a9bec9');poly(g['inner'],'#edf2f6');poly(profile(3),'#f4ba76')
# Three separated ordinary circular-arc rounded rectangles, ratio short edge*20/104.
from matplotlib.patches import FancyBboxPatch
bridges=[(-61.65,-37.5,-51.5,37.5),(51.5,-37.5,61.65,37.5),(-36.5,55.3,36.5,61.65)]
for x0,y0,x1,y1 in bridges:
 w=x1-x0;h=y1-y0;r=min(w,h)*20/104
 ax.add_patch(FancyBboxPatch((x0,y0),w,h,boxstyle=f'round,pad=0,rounding_size={r}',fc='#a54c23',ec='#a54c23',lw=.8))
poly(n['flattened_KiCad_contours']['outer'],'#488e71')
for i,q in enumerate(g['m2'],1):
 x,y=q['center'];ax.add_patch(Rectangle((x-11,y-40),22,80,fc='#bad2db',ec='#20536b',lw=.9,alpha=.45));ax.text(x,y,f'SSD{i}',fontsize=12,ha='center',va='center',rotation=90)
 ax.add_patch(Circle((x,50.8),2,fc='#e1ad69',ec='#985624',lw=1.1));ax.add_patch(Circle((x,50.8),.95,fc='#985624',ec='none'))
for k,v in n['components'].items():
 x0,y0,x1,y1=v['bbox']
 if k in ('J1','J2','J3','J4'):c='#ebd387'
 elif k in ('J10','J12','J13'):c='#1d6551'
 elif k.startswith('TP'):c='#f4c957'
 else:c='#293f4c'
 ax.add_patch(Rectangle((x0,y0),x1-x0,y1-y0,fc=c,ec='none',alpha=.95))
ax.set_title('122 × 122 mm 均热板 · 三个独立铜桥',fontproperties=font,fontsize=25,color='#173744',pad=12)
ax.text(0,59,'后铜桥',fontproperties=font,color='white',fontsize=12,ha='center',va='center')
ax.text(-55,20,'左铜桥',fontproperties=font,color='white',fontsize=12,ha='center',va='center',rotation=90)
ax.text(55,20,'右铜桥',fontproperties=font,color='white',fontsize=12,ha='center',va='center',rotation=90)
ax.text(0,-66,'左、右：75×10.15 mm；后：73×6.35 mm；三个独立圆角矩形',fontproperties=font,fontsize=11,ha='center',color='#173744')
fig.text(.5,.055,'浅橙：122×122 G4整片2mm VC；深棕：4mm盘湾内左右及后方铜桥翼；绿色：实际A22 PCB（102×36）。',fontproperties=font,fontsize=11,ha='center')
fig.text(.5,.03,'普通圆弧角 R1.95/R1.22；三桥仅由各自脊连接不同层；候选几何待装配验证。',fontproperties=font,fontsize=10,ha='center')
fig.savefig(H/'A22-122-VC-three-bridge-preview.png',dpi=170,bbox_inches='tight',facecolor=fig.get_facecolor())
