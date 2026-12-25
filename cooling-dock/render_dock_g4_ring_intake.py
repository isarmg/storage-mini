"""Actual imported STEP render and real Boolean cross section; no generated illustration."""
import argparse
from pathlib import Path
import cadquery as cq,numpy as np
from render_dock_g4 import render
from dock_full_face import box

def meshes(p):
 a=[]
 for n,g in p.items():
  if 'FAN_9GA' in n:c=(.23,.27,.30)
  elif 'COPPER' in n or 'QX19' in n:c=(.76,.46,.22)
  elif 'CENTRAL_SUPPORT' in n or 'FOOT' in n:c=(.20,.23,.27)
  elif 'DETACHABLE' in n:c=(.68,.72,.76)
  elif 'PSU' in n:c=(.35,.40,.45)
  else:c=(.60,.65,.70)
  v,t=g.tessellate(.15,.2)
  if t:a.append((n,np.array([(q.x,q.y,q.z) for q in v]),np.asarray(t),np.asarray(c)))
 return a

def main(path,out):
 out.mkdir(exist_ok=True,parents=True);a=cq.Assembly.importStep(str(path));p={n:o.obj.moved(o.loc) for n,o in a.objects.items() if o.obj is not None};m=meshes(p)
 render(m,-90,-90,(),4.1,(100,100,50)).save(out/'dock-g4-ring-bottom.png')
 render(m,-38,-25,(),3.9,(100,100,45)).save(out/'dock-g4-ring-underside.png')
 render(m,-38,30,(),4.1,(100,100,49)).save(out/'dock-g4-ring-closed.png')
 render(m,150,33,('CASE_G4','LIFT_OFF','TOP_SSD_CONTACT','PSU_DEFLECTOR_ROOF','FULL_WIDTH_TOP_SHROUD'),3.72,(100,100,48)).save(out/'dock-g4-ring-internal.png')
 clip=box(-1,75,-1,201,75.04,101);q={n:g.intersect(clip) for n,g in p.items()};q={n:g for n,g in q.items() if g.Volume()>1e-6}
 render(meshes(q),-90,0,(),5.4,(100,100,50),w=1280,h=700).save(out/'dock-g4-ring-section-y75.png')
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('step',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();main(a.step,a.out)
