"""Actual STEP readback render. One frame per 4mm bay, no substitute solid."""
from pathlib import Path
import cadquery as cq,numpy as np,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.font_manager import FontProperties
H=Path(__file__).resolve().parent
A=cq.Assembly.importStep(str(H/'unified-copper-frames-full-stack.step'))
font=FontProperties(fname='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
parts=[]
for n,o in A.objects.items():
 if o.obj is None:continue
 if n.startswith('PCM_'):continue # extremely thin film shown in actual model, hidden for visibility
 q=o.obj.moved(o.loc);vs,ts=q.tessellate(.13,.18)
 v=np.array([[p.x,p.y,p.z] for p in vs]);tri=np.asarray(ts,dtype=int)
 c=o.color.toTuple()[:3] if o.color else (.5,.5,.5)
 if n.startswith('unified_copper_frame'):c=(.84,.40,.13)
 if n.startswith('VC_nominal_'):c=(.68,.73,.77)
 if n.startswith('P7_open_section'):c=(.78,.81,.83)
 if n.startswith('carrier_'):c=(.15,.37,.25)
 if '_module_PCB' in n:c=(.12,.29,.29)
 if '_top_component_envelope' in n or '_bottom_component_envelope' in n:c=(.16,.20,.25)
 parts.append((n,v,tri,c))
def top_plot(ax):
 tris=[];cols=[];zs=[]
 for n,v,idx,c in parts:
  if not(n in ('P7_open_section','carrier_3','unified_copper_frame_bay_3','data_FPC_3') or n.startswith('L3_')):continue
  t=v[idx];norm=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);mask=np.abs(norm[:,2])>1e-8
  for t1 in t[mask]:
   tris.append(t1[:,:2]);zs.append(t1[:,2].mean());cols.append(c)
 o=np.argsort(zs);ax.add_collection(PolyCollection([tris[i] for i in o],facecolors=[cols[i] for i in o],edgecolors='none',antialiaseds=False))
 ax.set(xlim=(-67,67),ylim=(67,-67),aspect='equal');ax.axis('off')
 for i,x in enumerate((-36.75,-12.25,12.25,36.75),1):ax.text(x,10,'SSD '+str(i),ha='center',color='white',fontsize=12)
 ax.text(0,58,'一体式铜框',fontproperties=font,color='white',ha='center',va='center',fontsize=14)
 ax.text(0,-64,'前端保留母座与排线',fontproperties=font,ha='center',va='center',fontsize=11)
def mode3(ax,exploded):
 # Orthographic software z-buffer on actual STEP tessellation. Opaque faces
 # avoid misleading transparent painter-order triangular overlap artifacts.
 w,h=1200,900;im=np.full((h,w,3),[243,245,247],dtype=np.uint8);depth=np.full((h,w),-1e9,dtype=np.float32)
 el,az=np.deg2rad([29,-105]);cam=np.array([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)])
 rt=np.array([-np.sin(az),np.cos(az),0.]);up=np.cross(cam,rt)
 basis=np.stack([rt,up,cam],axis=1);origin=np.array([0,0,49 if exploded else 37])
 scale=7.25 if exploded else 7.45
 for n,v,idx,c in parts:
  if n=='P7_open_section' or n.startswith('actual_124mm_top_lid') or n.startswith('carrier_insulator'):continue
  if exploded and n.startswith(('data_FPC_','power_vertical_','host_','P7_mainboard')):continue
  v=v.copy()
  if n.startswith('VC_nominal_') and exploded:v[:,2]+=(int(n[-1])-1)*12
  elif n.startswith('unified_copper_frame_') and exploded:v[:,2]+=(int(n[-1])-1)*12+4
  elif n.startswith(('carrier_','L')) and exploded:
   lev=int(n[-1]) if n.startswith('carrier_') else int(n[1]);v[:,2]+=(lev-1)*12+4
  q=(v-origin)@basis
  q[:,0]=q[:,0]*scale+w/2;q[:,1]=h/2-q[:,1]*scale
  for ids in idx:
   xyz=q[ids];a,b,d=xyz
   x0=max(0,int(np.floor(xyz[:,0].min())));x1=min(w-1,int(np.ceil(xyz[:,0].max())))
   y0=max(0,int(np.floor(xyz[:,1].min())));y1=min(h-1,int(np.ceil(xyz[:,1].max())))
   if x1<x0 or y1<y0:continue
   det=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])
   if abs(det)<1e-8:continue
   yy,xx=np.ogrid[y0:y1+1,x0:x1+1];xx=xx+.5-a[0];yy=yy+.5-a[1]
   t=((d[1]-a[1])*xx-(d[0]-a[0])*yy)/det;u=(-(b[1]-a[1])*xx+(b[0]-a[0])*yy)/det
   z=a[2]+t*(b[2]-a[2])+u*(d[2]-a[2]);dep=depth[y0:y1+1,x0:x1+1]
   ok=(t>=-1e-5)&(u>=-1e-5)&(t+u<=1.00001)&(z>dep)
   if not ok.any():continue
   nrm=np.cross(v[ids[1]]-v[ids[0]],v[ids[2]]-v[ids[0]]);ln=np.linalg.norm(nrm)
   if ln<1e-10:continue
   shade=.66+.34*abs(nrm@np.array([-.35,-.4,.85])/ln);color=np.asarray(np.clip(np.array(c)*shade*255,0,255),dtype=np.uint8)
   dep[ok]=z[ok];im[y0:y1+1,x0:x1+1][ok]=color
 ax.imshow(im);ax.axis('off')
fig,ax=plt.subplots(figsize=(8,8),facecolor='#f3f5f7');top_plot(ax);ax.set_title('顶视剖开 · 2854.4 mm² 一体式铜桥',fontproperties=font,fontsize=19);fig.text(.5,.05,'实际STEP读回；顶盖与PCM暂隐藏以显示结构',ha='center',fontproperties=font,fontsize=11);fig.savefig(H/'assembled-top.png',dpi=170,bbox_inches='tight');plt.close(fig)
fig=plt.figure(figsize=(13.4,6.4),facecolor='#f3f5f7')
for i,(ex,title) in enumerate([(False,'真实装配 · 三层一体铜框'),(True,'爆炸视图 · 每层一整块铜框')]):
 ax=fig.add_subplot(1,2,i+1,);mode3(ax,ex);ax.set_title(title,fontproperties=font,fontsize=16)
fig.suptitle('SM128 · 3.8 mm 铜 + 双面0.1 mm相变片',fontproperties=font,fontsize=22,y=.96);fig.text(.5,.06,'铜框由真实CAD生成，均热板为银灰色；爆炸图仅为显示，未改变装配间距。',ha='center',fontproperties=font,fontsize=11);fig.savefig(H/'assembled-3d.png',dpi=155);plt.close(fig)
