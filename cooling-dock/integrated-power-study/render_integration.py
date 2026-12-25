"""Actual XBF assembly with two exact PCB outlines and component placement envelopes."""
import cadquery as cq,numpy as np,json,pathlib,sys
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent))
from render_dock_g4 import render
from outline_geometry import solid
src=pathlib.Path(sys.argv[1]);D=json.loads((R/'mechanical-fit.json').read_text())
a=cq.Assembly.load(str(src),'XBF');p={n:o.obj.moved(o.loc) for n,o in a.objects.items() if o.obj is not None}
shell=p.pop('CASE_G4');p['ACTUAL_G4_FLOOR']=cq.Compound.makeCompound([f for f in shell.Faces() if f.BoundingBox().zmax<11.000001 and f.BoundingBox().zmin<10.999]);p={n:g for n,g in p.items()if not any(k in n for k in ['LIFT_OFF','TOP_SSD_CONTACT','FULL_WIDTH_TOP_SHROUD'])}
def box(b):return cq.Workplane().box(b[3]-b[0],b[4]-b[1],b[5]-b[2],centered=False).translate(b[:3]).val()
palette={'central':(.13,.35,.19),'auxiliary':(.08,.41,.35),'PD_power_vertical_A1':(.47,.70,.30),'PD_panel_A2':(.35,.65,.23)}
def color(n):
 if n.startswith('PCB_'):return palette[n[4:]]
 if n in {'PART_C'+str(i) for i in [217,508,611,612,613,614,615,616]}:return (.82,.84,.86)
 if n.startswith('PART_'):
  return (.67,.49,.29) if n[5]=='C' else (.79,.74,.65) if n[5]=='J' else (.20,.22,.24)
 if 'QX19' in n:return (.22,.25,.27)
 if 'LOP60048' in n:return (.40,.44,.46)
 if 'COPPER' in n:return (.76,.46,.22)
 if 'FAN' in n:return (.22,.25,.28)
 if 'GUIDE' in n:return (.30,.56,.63)
 return (.67,.70,.74)
for n,poly in D['outline'].items():
 p['PCB_'+n]=solid(cq,poly)
for n,b in D['retained_board_boxes'].items():p['PCB_'+n]=box(b)
for n,b in D['component_boxes'].items():
 if n in {'C'+str(i)for i in [217,508,611,612,613,614,615,616]}:
  p['PART_'+n]=cq.Workplane().cylinder(b[5]-b[2],min(b[3]-b[0],b[4]-b[1])/2,centered=(True,True,False)).translate(((b[0]+b[3])/2,(b[1]+b[4])/2,b[2])).val()
 else:p['PART_'+n]=box(b)
m=[]
for n,g in p.items():
 v,t=g.tessellate(.18,.27)
 if t:m.append((n,np.array([(q.x,q.y,q.z)for q in v]),np.asarray(t),np.array(color(n))))
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';f=ImageFont.truetype(font,22,index=2);ft=ImageFont.truetype(font,30,index=2)
def label(im,name,sub):
 z=Image.new('RGB',(im.width+390,im.height),(242,245,248));z.paste(im,(0,0));d=ImageDraw.Draw(z);x=im.width+5;d.text((x,25),'合板 / 4 PCB 方案',font=ft,fill=(30,43,50));d.text((x,68),sub,font=f,fill=(65,78,89))
 y=145
 for k,s in [('central','中央控制 + SPR + 门控'),('auxiliary','辅助电源 + 6mF + 保护'),('PD_power_vertical_A1','竖置 PD 功率 A1（保留）'),('PD_panel_A2','USB-C A2 面板（保留）')]:
  col=tuple(int(c*255)for c in palette[k]);d.rectangle((x,y,x+24,y+24),fill=col);d.text((x+38,y-2),s,font=f,fill=(30,43,50));y+=52
 d.text((x,y+55),'真实原装配 + 新实板轮廓',font=f,fill=(90,45,35));d.text((x,y+100),'器件名义包络，未布线',font=f,fill=(90,45,35));d.text((x,y+145),'全部 DNP / 禁止上电',font=f,fill=(165,50,31));z.save(R/name)
vis=[v for v in m if v[0].startswith(('PCB_','PART_')) or v[0]=='ACTUAL_G4_FLOOR']
label(render(vis,-90,90,(),4.2,(100,100,49),w=1000,h=1000),'integrated-board-only.png','仅隐藏机械件展示 PCB')
label(render(m,-90,90,(),4.2,(100,100,49),w=1000,h=1000),'integrated-dock-top.png','开盖俯视 / 壳侧壁隐藏')
label(render(m,135,37,(),3.55,(100,100,49),w=1000,h=1000),'integrated-dock-iso.png','开盖斜视 / 壳侧壁隐藏')
