"""Annotated plan view of the saved boards. KiCad Python + Pillow."""
from functools import lru_cache
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
from verify import G, HOST, HERE, check, corners, pos, p
from lands import BLOCKS
import e1s_layout as E

W,H = 1580,1030
S = 2
img = Image.new('RGB',(W*S,H*S),'#f4f7f8')
d = ImageDraw.Draw(img)
ink,sub,green,red = '#112c3c','#445f70','#126453','#bb3b29'
board,connector,block = '#257664','#f3b945','#173343'


@lru_cache(None)
def font(size,bold):
    for family in [('C:/Windows/Fonts/msyh.ttc','C:/Windows/Fonts/msyhbd.ttc'),
                   ('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
                    '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')]:
        path = family[int(bold)]
        if Path(path).exists():
            return ImageFont.truetype(path,size*S,index=2 if 'Noto' in path else 0)
    raise FileNotFoundError('Microsoft YaHei or Noto Sans CJK required')


def text(x,y,msg,size=21,color=ink,bold=False,anchor='lm'):
    d.text((x*S,y*S),msg,fill=color,font=font(size,bold),anchor=anchor)


def panel(cx,code):
    outline,holes,slots,fp,b = check(code)
    m = code=='M2'
    scale = 5.05
    def px(x,y):
        return (round((cx+scale*x)*S),round((507+scale*y)*S))
    def poly(points,fill,stroke=None):
        d.polygon([px(x,y) for x,y in points],fill,stroke,width=S)
    def rect(x,y,w,h,fill,stroke=None):
        poly(corners(x,y,w,h),fill,stroke)
    def tag(x,y,s,color='white',size=16):
        u,v = px(x,y)
        text(u/S,v/S,s,size,color,True,'mm')
    title = 'M.2  2280   ·   A5' if m else 'E1.S  1C   ·   A1'
    info = '5 槽   /   板厚 0.80 mm' if m else '3 槽   /   板厚 1.93 mm'
    text(cx-334,138,title,31,ink,True)
    text(cx+334,140,info,21,sub,False,'rm')
    poly(G['inner'],'#dce5e8','#96aab2')
    poly(outline,board,'#195242')
    for h in holes:
        poly(h,'#f4f7f8')
    for ref,f in fp.items():
        x,y = pos(f.GetPosition())
        if 'TBD NO PADS' in f.GetValue():
            kind = str(f.GetFPID().GetLibItemName())[4:]
            w,h,_ = BLOCKS[kind]
            rect(x,y,w,h,block)
            if kind=='BTB':
                tag(x,y,'J10   PCIe',size=14)
            if kind=='12V':
                tag(x,y,'12V',size=13)
        if m and ref=='J10':
            rect(x,y,18.6,3.38,connector)
            for a in f.Pads():
                u,v=pos(a.GetPosition())
                rect(u,v,.2,.7,'#fff8b1')
        if ref.startswith('TP'):
            size = .5 if len(ref)>3 else 1
            rect(x,y,size,size,'#fbd16d')
    for row in slots:
        x,y,w,h = row['body']
        a,v = row['datum']
        vert = w<h
        if m:
            rect(x,y,w,h,'#bbdbcf','#4b9484')
            if vert:
                rect(a,v+3.315,23.8,8.75,connector)
            else:
                rect(a+3.315,v,8.75,23.8,connector)
            u,q = pos(fp['H'+row['ref'][1:]].GetPosition())
            d.ellipse([px(u-3.25,q-3.25),px(u+3.25,q+3.25)],'#f6d67b')
            d.ellipse([px(u-2.1,q-2.1),px(u+2.1,q+2.1)],'#f4f7f8')
        else:
            poly(E.body(a,v),'#cbddeb','#7698b0')
            # Highlight only the portion of the nominal SSD beyond the actual inner wall.
            for j in range(round(h*scale*S)+1):
                yy = y-h/2+j/(scale*S)
                edge = max((-c-bb*yy)/aa for aa,bb,c in G['inner_planes'] if aa<0)
                if edge>x-w/2:
                    d.line([px(x-w/2,yy),px(edge,yy)],fill='#dc5742',width=2)
            rect(a-4.46,v,8.92,22.18,connector)
            rect(a+1.10,v,10.35,29.1,connector)
            for s in (-1,1):
                d.ellipse([px(a+2.03,v+s*11.43-1.2),px(a+4.43,v+s*11.43+1.2)],block)
        tag(x,y,row['ref']+('   /   2280' if m and not vert else '' if m else '   /   111.49 × 31.50'),ink,19)
    for item in HOST['components']:
        if item['ref'] in ('J3','J4'):
            rect(item['x'],item['y'],item['w'],item['d'],'#8596a0','#617886')
    if m:
        notes = ['5 个下沉开窗，尾孔中心距定位孔基线 84.50 mm。',
                 '固定脚距槽边最窄 0.135 mm，低于默认 0.50 mm。']
    else:
        notes = ['中槽净空 1.97 mm，上下两槽左端仍与内壁干涉。',
                 '夹板座名义总高 9.00 mm，超过层高 3.00 mm。']
    for i,note in enumerate(notes):
        text(cx-334,868+37*i,note,21,sub if i==0 else red, i==1)
    return outline,slots,fp,b


text(55,54,'Storage Mini    /    硬盘板装配投影',36,ink,True)
text(1525,57,'SM128-L50     /     单层俯视     ·     禁止投板',21,red,True,'rm')
d.line((55*S,97*S,1525*S,97*S),fill='#c3d1d7',width=2*S)
panel(390,'M2')
outline,slots,fp,pcb = panel(1190,'E1S')
d.line((55*S,947*S,1525*S,947*S),fill='#c3d1d7',width=2*S)
for x,color,title in [(55,board,'PCB'),(199,connector,'母座包络'),(392,block,'电路预留'),(596,'#8596a0','主板 USB-C'),(816,'#dc5742','越过内壁')]:
    d.rectangle((x*S,977*S,(x+18)*S,995*S),color)
    text(x+31,986,title,19,sub)
text(1525,986,'浅色为盘体投影，装配公差待核。',19,sub,False,'rm')
img.resize((W,H),Image.Resampling.LANCZOS).save(HERE/'fit.png')

# Dedicated A1 view. Keep the left pane at the same scale as the overview.
left = img.crop((825*S,110*S,1555*S,833*S))
img = Image.new('RGB',(W*S,990*S),'#f4f7f8')
d = ImageDraw.Draw(img)
img.paste(left,(22*S,8*S+103*S))
text(55,54,'Storage Mini    /    E1.S 端板改版',36,ink,True)
text(1525,57,'SM128-L50    ·    128 × 128 × 50 mm    /    禁止投板',21,red,True,'rm')
d.line((55*S,97*S,1525*S,97*S),fill='#c3d1d7',width=2*S)
text(809,138,'母座间的测试支臂',29,ink,True)
text(1525,138,'J1 与 J2 之间  ·  局部放大',18,sub,False,'rm')
# Clip the real KiCad contour and routing to a small region at the first gap.
detail = Image.new('RGB',(716*S,310*S),'#dce5e8')
zoom = ImageDraw.Draw(detail)
cy = pos(fp['TP11'].GetPosition())[1]
def dz(x,y):
    return round((x-42)*34*S),round((155+(y-cy)*34)*S)
def detail_poly(loop,colour):
    zoom.polygon([dz(x,y) for x,y in loop],colour)
detail_poly(outline,board)
for slot in slots[:2]:
    x,y=slot['datum']
    detail_poly(E.body(x,y),'#cbddeb')
    detail_poly(corners(x-4.46,y,8.92,22.18),connector)
    detail_poly(corners(x+1.10,y,10.35,29.1),connector)
for t in pcb.GetTracks():
    if t.Type()!=p.PCB_VIA_T and t.GetNetname() in ('GND','S1_12V'):
        zoom.line([dz(*pos(t.GetStart())),dz(*pos(t.GetEnd()))],
                  '#ffde76' if t.GetNetname()=='S1_12V' else '#97dfca',max(1,round(t.GetWidth()/1e6*34*S)))
for ref in ('TP11','TP21'):
    x,y=pos(fp[ref].GetPosition())
    detail_poly(corners(x,y,.5,.5),'#ffdf73')
zoom.ellipse([dz(48.25-.30,cy-.30),dz(48.25+.30,cy+.30)],'#9cd9ba')
zoom.ellipse([dz(48.25-.15,cy-.15),dz(48.25+.15,cy+.15)],ink)
img.paste(detail,(809*S,180*S))
for x,lab,offset in [(47.5,'GND',-86),(49.5,'12 V',86)]:
    u=809+(x-42)*34
    d.line([(u*S,324*S),(u*S,285*S),((u+offset)*S,259*S)],fill=ink,width=2*S)
    text(u+offset,239,lab,20,ink,True,'mm')
text(1167,536,'支臂宽 1.645 mm，细线只用于测压。',20,sub,False,'mm')
for x,lab in [(810,'盘位'),(975,'母座右移'),(1190,'原净空'),(1378,'新版净空')]:
    text(x,604,lab,20,sub,True)
for i,row in enumerate(slots):
    yy=660+58*i
    d.line((810*S,(yy-30)*S,1525*S,(yy-30)*S),fill='#c3d1d7',width=S)
    val=row['body_clearance_mm']
    for x,lab in [(810,row['ref']),(975,f"{row['datum'][0]-51.15:.2f} mm"),
                  (1190,'−1.33 mm' if i==1 else '−3.83 mm'),(1378,f'{val:+.2f} mm')]:
        text(x,yy,lab,21,ink if x<1378 else red if val<0 else green,x==1378)
text(1167,824,'净空按盘体到内壁的法向距离估算，负值表示干涉。',18,sub,False,'mm')
d.line((55*S,858*S,1525*S,858*S),fill='#c3d1d7',width=2*S)
text(55,900,'32 mm 中心距   /   盘间净距 0.50 mm   /   右侧板边内收 0.32 mm',22,ink,True)
text(55,947,'橙色为母座，浅蓝色为盘体。两处红色盘角仍越过内壁，9 mm 母座也高于 6 mm 层高。',21,red)
img.resize((W,990),Image.Resampling.LANCZOS).save(HERE/'E1S-fit.png')
