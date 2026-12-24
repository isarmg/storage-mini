"""Actual native PCB copper polygons, tracks and via annuli; top-view XY both sides."""
import cairo,pcbnew as p,math
from pathlib import Path
from host12_a26 import pos
H=Path(__file__).resolve().parent;b=p.LoadBoard(str(H/'SM128-mainboard.kicad_pcb'))
f={x.GetReference():x for x in b.GetFootprints()}
w,h=1600,1470;sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h);c=cairo.Context(sf)
def col(n):
 if n=='GND':return (.23,.69,.50)
 if n=='CLK5V_BUS':return (.25,.63,.91)
 if n=='CLK5V_FUSED_IN' or n=='BUCK12_VIN':return (.9,.30,.18)
 if n=='CLK5V_SW' or n=='CLK5V_BOOT':return (.97,.66,.26)
 if n.startswith('CLK5V_'):return (.90,.88,.4)
 if n.startswith('CLK_'):
  if n.endswith('3V3_LOCAL'):return (.57,.43,.92)
  if n.endswith('RX_3V3'):return (.80,.37,.83)
  if n.endswith('PLL_3V3'):return (.97,.66,.26)
  if n.endswith('IO_3V3'):return (.28,.83,.85)
  return (.9,.88,.4)
 if n.startswith('TRAY12_SRC'):return (.8,.26,.2)
 if n.startswith('TRAY'):return (.96,.54,.25)
 if not n:return (.63,.65,.69)
 return (.76,.57,.32)
def label(text,x,y,size=22):
 c.set_source_rgb(.10,.13,.16);c.select_font_face('Sans');c.set_font_size(size);c.move_to(x,y);c.show_text(text)
def polygon(q,offset,scale):
 for i in range(q.OutlineCount()):
  outlines=[q.COutline(i)]+[q.CHole(i,j) for j in range(q.HoleCount(i))]
  for poly in outlines:
   for j in range(poly.PointCount()):
    a=pos(poly.CPoint(j));X=offset[0]+a[0]*scale;Y=offset[1]+a[1]*scale
    if j==0:c.move_to(X,Y)
    else:c.line_to(X,Y)
   c.close_path()
 c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD);c.fill()
c.set_source_rgb(.965,.97,.975);c.paint()
label('A31 | independent clock power: local LDOs and 5V buck',45,42,29)
label('Top-view coordinates both sides. Gray = unassigned pads; no CPU clock paths fabricated.',45,76,20)
for i,ref in enumerate(['U57','U59']):
 center=pos(f[ref].GetPosition())
 for j,layer in enumerate([p.F_Cu,p.B_Cu]):
  xx=45+i*780;yy=120+j*620;pw,ph=730,565;scale=23 if ref=='U59' else 28
  label(ref+' – '+b.GetLayerName(layer),xx,yy-8,23)
  c.save();c.rectangle(xx,yy,pw,ph);c.clip();c.set_source_rgb(.10,.16,.17);c.paint()
  off=(xx+pw/2-center[0]*scale,yy+ph/2-center[1]*scale)
  for z in b.Zones():
   if z.GetIsRuleArea() or z.GetLayer()!=layer:continue
   c.set_source_rgba(*col(z.GetNetname()),.38);polygon(z.GetFilledPolysList(layer),off,scale)
  for t in b.GetTracks():
   if isinstance(t,p.PCB_VIA):
    if not t.IsOnLayer(layer):continue
    x,y=pos(t.GetPosition());X=off[0]+x*scale;Y=off[1]+y*scale
    c.set_source_rgb(*col(t.GetNetname()));c.arc(X,Y,p.ToMM(t.GetWidth(layer))/2*scale,0,2*math.pi);c.fill()
    c.set_source_rgb(.10,.16,.17);c.arc(X,Y,p.ToMM(t.GetDrillValue())/2*scale,0,2*math.pi);c.fill();continue
   if t.GetLayer()!=layer:continue
   x,y=pos(t.GetStart());u,v=pos(t.GetEnd());c.set_source_rgb(*col(t.GetNetname()));c.set_line_width(p.ToMM(t.GetWidth())*scale);c.set_line_cap(cairo.LINE_CAP_ROUND)
   c.move_to(off[0]+x*scale,off[1]+y*scale);c.line_to(off[0]+u*scale,off[1]+v*scale);c.stroke()
  for z in b.GetFootprints():
   for a in z.Pads():
    if not a.IsOnLayer(layer) or not a.GetNumber():continue
    c.set_source_rgb(*col(a.GetNetname()))
    poly=p.SHAPE_POLY_SET();a.TransformShapeToPolygon(poly,layer,0,1000,p.ERROR_OUTSIDE);polygon(poly,off,scale)
  c.set_source_rgb(.96,.96,.96);bw,bh=(6.95,5) if ref=='U59' else (2.1,2.1);c.rectangle(off[0]+(center[0]-bw/2)*scale,off[1]+(center[1]-bh/2)*scale,bw*scale,bh*scale);c.set_line_width(1);c.set_dash([5,4]);c.stroke();c.set_dash([])
  c.restore()
for k,(n,l) in enumerate([('GND','GND'),('CLK5V_BUS','5V bus'),('CLK_A_3V3_LOCAL','3V3 local'),('CLK5V_SW','SW / BOOT'),('CLK5V_PG','PG / EN / FB'),('CLK5V_FUSED_IN','fused VIN'),('TRAY12_SRC','12V input'),('TRAY3_12V','12V output'),('','unassigned')]):
 x=45+(k%5)*300;y=1370+(k//5)*43;c.set_source_rgb(*col(n));c.rectangle(x,y-17,25,21);c.fill();label(l,x+35,y,19)
sf.write_to_png(str(H/'renders/A31-clock-power-copper.png'))
