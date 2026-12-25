"""Actual STEP B-Rep renders of crossflow geometry."""
from pathlib import Path
import argparse
import numpy as np,cadquery as cq
from render_dock_g4 import render
from dock_full_face import box
from PIL import Image,ImageDraw,ImageFont

def mesh(p):
 out=[]
 for n,g in p.items():
  if 'FAN_9GA' in n or 'FOOT' in n:c=(.23,.27,.30)
  elif 'COPPER' in n:c=(.76,.46,.22)
  elif 'QX19_MAIN' in n or 'QX19_HORIZONTAL' in n or 'QX19_SUCTION_TANK' in n:c=(.25,.29,.34)
  elif 'QX19' in n:c=(.43,.46,.50)
  elif 'LOP60048' in n:c=(.29,.48,.34)
  elif 'FIREWALL' in n:c=(.27,.49,.67)
  else:c=(.64,.69,.74)
  v,t=g.tessellate(.15,.2)
  if t:out.append((n,np.array([(q.x,q.y,q.z) for q in v]),np.asarray(t),np.array(c)))
 return out

def label_top(src,dst):
 im=Image.open(src).convert('RGB');d=ImageDraw.Draw(im);col=(24,101,156);font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',22,index=2)
 for yy in (400,745):
  for x0,x1 in ((38,180),(1040,1182)):
   d.line((x0,yy,x1,yy),fill=col,width=6);d.polygon([(x1,yy),(x1-19,yy-11),(x1-19,yy+11)],fill=col)
 d.text((52,350),'冷凝进风',font=font,fill=col);d.text((52,695),'电源进风',font=font,fill=col)
 d.text((1052,350),'冷凝出风',font=font,fill=col);d.text((1052,695),'电源出风',font=font,fill=col)
 d.text((260,22),'俯视真CAD：黑灰压缩机、绿电源、蓝隔板、橙翅片',font=font,fill=(40,48,58));im.save(dst)

def main(path,out):
 out.mkdir(exist_ok=True,parents=True);a=cq.Assembly.importStep(str(path));p={n:o.obj.moved(o.loc) for n,o in a.objects.items() if o.obj is not None};m=mesh(p)
 render(m,140,28,(),3.9,(100,100,49)).save(out/'dock-g4-crossflow-inlet.png')
 render(m,-38,30,(),4.1,(100,100,49)).save(out/'dock-g4-crossflow-outlet.png')
 render(m,135,37,('CASE_G4','LIFT_OFF','TOP_SSD_CONTACT','FULL_WIDTH_TOP_SHROUD'),3.8,(100,100,48)).save(out/'dock-g4-crossflow-internal.png')
 render(m,-90,90,('LIFT_OFF','TOP_SSD_CONTACT','FULL_WIDTH_TOP_SHROUD'),4.1,(100,100,50)).save(out/'dock-g4-crossflow-top.png')
 label_top(out/'dock-g4-crossflow-top.png',out/'dock-g4-crossflow-top-labeled.png')
 cut=dict(p);cut['CASE_G4']=p['CASE_G4'].intersect(box(-1,-1,-1,201,201,11));render(mesh(cut),135,37,('LIFT_OFF','TOP_SSD_CONTACT','FULL_WIDTH_TOP_SHROUD'),3.8,(100,100,48)).save(out/'dock-g4-crossflow-internal.png')
 render(m,-90,-90,(),4.1,(100,100,50)).save(out/'dock-g4-crossflow-bottom.png')
 q={n:g.intersect(box(75,-1,-1,75.04,201,101)) for n,g in p.items()};q={n:g for n,g in q.items() if g.Volume()>1e-6}
 render(mesh(q),180,0,(),5.4,(100,100,50),w=1280,h=700).save(out/'dock-g4-crossflow-section-x75.png')
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('step',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();main(a.step,a.out)
