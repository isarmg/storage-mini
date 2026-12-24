"""Independent planar area/edge integration of the three nominal solid copper bridges."""
from pathlib import Path
import json,math,sys,numpy as np
from scipy.spatial import ConvexHull,HalfspaceIntersection
H=Path(__file__).resolve().parent;R=H.parents[1]
sys.path.insert(0,str(R/'mac-enclosure-profiles/source'))
from print_models.g4 import selected_profile
P=selected_profile('mac-mini')
def profile(of):
 sc=128/127;q=np.asarray(P.position(np.linspace(0,1,1025),of/sc))*sc;out=[]
 for k in range(4):
  def rot(p):
   x,y=p.T;return np.array([(x,y),(y,-x),(-x,-y),(-y,x)][k]).T
  out.extend((rot(q),rot(q[::-1,::-1])))
 return np.concatenate(out)
def rr(a):
 x0,y0,x1,y1=a;r=min(x1-x0,y1-y0)*20/104
 out=[]
 for x,y,ang in [(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)]:
  t=np.deg2rad(np.linspace(ang,ang+90,129));out.extend(np.array([x+r*np.cos(t),y+r*np.sin(t)]).T)
 return np.array(out)
def area(p):return ConvexHull(p).volume
def intersection_area(a,b,center):
 E=np.concatenate([ConvexHull(a).equations,ConvexHull(b).equations])
 return area(HalfspaceIntersection(E,center).intersections)
def sep(p,q):
 E=ConvexHull(q).equations
 return -np.max(p@E[:,:2].T+E[:,2])
cfg=json.load(open(R/'design.json'))['alternative_drive_boards']['m2']['independent_copper_bridges']
vc=profile(3);shell=profile(2);sp=[rr(q) for q in cfg['spine_xy_mm']];wing=[rr(q) for q in cfg['wing_xy_mm']]
out=[]
for i,(a,b) in enumerate(zip(sp,wing)):
 center=np.mean(b,axis=0); c=intersection_area(b,vc,center)
 # Spine straight edge along x/y=61, exact side contact per 2mm plate.
 L=46-2*.65*20/104
 v=6*area(a)+12*area(b)
 out.append({'bridge':('left','right','rear')[i],'spine_mm2':area(a),'wing_mm2':area(b),'face_contact_each_mm2':c,'side_contact_each_mm2':2*L,'VC_contact_each_mm2':[c+2*L,2*c+2*L,2*c+2*L],'volume_mm3':v,'mass_kg':v*8.96e-6,'ideal_R_K_W':3*(2/area(a)+4/area(b))*1000/390,'minimum_shell_gap_mm':sep(b,shell)})
print(json.dumps({'bridges':out,'nominal_total_mass_kg':sum(q['mass_kg'] for q in out),'total_nominal_VC_contact_mm2':[sum(q['VC_contact_each_mm2'][i] for q in out) for i in range(3)],'ideal_parallel_vertical_R_K_W':1/sum(1/q['ideal_R_K_W'] for q in out),'note':'Contact is ideal coincident interface only; TIM, contact pressure, practical bridge fabrication and thermal performance not qualified.'},indent=2))
