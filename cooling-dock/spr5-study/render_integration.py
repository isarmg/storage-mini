"""Actual native dock with nominal PCB candidate envelopes, open lid views."""
import cadquery as cq,numpy as np,json,pathlib,sys
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(R.parent))
from render_dock_g4 import render
src=pathlib.Path(sys.argv[1]);D=json.loads((R/'combined-mechanical-fit.json').read_text())
a=cq.Assembly.load(str(src),'XBF');p={n:o.obj.moved(o.loc) for n,o in a.objects.items() if o.obj is not None}
# Preserve exact floor faces in the cutaway, omit dense side walls/lid only for viewing.
shell=p.pop('CASE_G4');p['ACTUAL_G4_FLOOR']=cq.Compound.makeCompound([f for f in shell.Faces() if f.BoundingBox().zmax<11.000001 and f.BoundingBox().zmin<10.999])
p={n:g for n,g in p.items() if not any(k in n for k in ['LIFT_OFF','TOP_SSD_CONTACT','FULL_WIDTH_TOP_SHROUD'])}
palette={'LV':(0.27,.65,.36),'PD_power':(.47,.70,.30),'PD_panel_A2_replaces_A1':(.28,.58,.28),'12_to_3V3':(.45,.64,.36),'48_to_12_Low':(.25,.72,.54),'48_to_12_C8':(.25,.72,.54),'reverse_guard':(.36,.74,.40),'SPR5':(.14,.48,.86),'VBUS_GATE':(.67,.30,.75),'PD_HOLD':(.90,.58,.18),'PP5V_GUARD':(.05,.68,.73)}
def color(n):
 if n.startswith('PCB_'):
  n=n[4:]
  for k,v in palette.items():
   if n==k or n.startswith(k+'_'):return v
 if 'QX19' in n:return (.22,.25,.27)
 if 'LOP60048' in n:return (.40,.44,.46)
 if 'COPPER' in n:return (.76,.46,.22)
 if 'FAN' in n:return (.22,.25,.28)
 if 'GUIDE' in n:return (.30,.56,.63)
 return (.67,.70,.74)
def box(b):
 return cq.Workplane().box(b[3]-b[0],b[4]-b[1],b[5]-b[2],centered=False).translate(b[:3]).val()
for n,b in (D['old_board_boxes']|D['candidate_board_boxes']).items():p['PCB_'+n]=box(b)
def mesh(P):
 out=[]
 for n,g in P.items():
  v,t=g.tessellate(.18,.27)
  if t:out.append((n,np.array([(q.x,q.y,q.z) for q in v]),np.asarray(t),np.array(color(n))))
 return out
m=mesh(p)
font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';f=ImageFont.truetype(font,22,index=2);ft=ImageFont.truetype(font,30,index=2)
legend=[('SPR5','48V→5V / 15W'),('VBUS_GATE','VBUS 双断开 / 放电'),('PD_HOLD','保持电源 940µF'),('PP5V_GUARD','5V eFuse / 反灌保护'),('LV','低压控制 A1'),('PD_power','PD 功率 A1'),('PD_panel_A2_replaces_A1','USB-C 面板 A2'),('48_to_12_Low','辅助 48V→12V'),('12_to_3V3','辅助 12V→3.3V'),('reverse_guard','原48V反灌保护')]
def label(im,path,sub):
 z=Image.new('RGB',(im.width+390,im.height),(242,245,248));z.paste(im,(0,0));d=ImageDraw.Draw(z);x=im.width+3;d.text((x,25),'控制与 PD 电源板',font=ft,fill=(30,43,50));d.text((x,68),sub,font=f,fill=(65,78,89))
 y=150
 for k,s in legend:
  col=tuple(int(c*255) for c in palette[k]);d.rectangle((x,y,x+24,y+24),fill=col);d.text((x+38,y-2),s,font=f,fill=(30,43,50));y+=48
 d.text((x,y+30),'真实原装配 + 名义板包络',font=f,fill=(90,45,35));d.text((x,y+70),'无布线 / DNP / 禁止上电',font=f,fill=(165,50,31));d.text((x,y+110),'浅色底板为实际G4内底',font=f,fill=(65,78,89));z.save(R/path)
label(render(m,-90,90,(),4.2,(100,100,49),w=1000,h=1000),'dock-board-integration-top.png','开盖俯视 / 外壳侧壁隐藏')
label(render(m,135,37,(),3.55,(100,100,49),w=1000,h=1000),'dock-board-integration-iso.png','开盖斜视 / 外壳侧壁隐藏')
# PCB visibility-only view: keep actual floor, omit original equipment to reveal low boards.
label(render([v for v in m if v[0].startswith('PCB_') or v[0]=='ACTUAL_G4_FLOOR'],-90,90,(),4.2,(100,100,49),w=1000,h=1000),'dock-board-integration-board-only.png','仅隐藏机械设备以展示PCB')
