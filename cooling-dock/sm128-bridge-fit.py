"""Planar upper-bound for straight vertical copper side bridges in current M.2 A0.
Uses actual KiCad board outer contour and existing 128 mm inner polyline. No rail
is added to the assembly: connector/FPC/TIM/fastener/VC edge details may reduce clearance.
"""
import json, pathlib, math, sys
from functools import lru_cache
import pcbnew as p
R=pathlib.Path(__file__).resolve().parent.parent
g=json.loads((R/'mechanical/geometry.json').read_text())
d=json.loads((R/'design.json').read_text())
assert d['platform']=='SM128-L50' and d['outer_mm']==[128,128,50]
board=p.LoadBoard(str(R/'storage/pcb/SM128-M2.kicad_pcb'))
s=p.SHAPE_POLY_SET();assert board.GetBoardPolygonOutlines(s,False) and s.OutlineCount()==1
o=s.Outline(0)
outer=[(p.ToMM(o.CPoint(i).x)-75,p.ToMM(o.CPoint(i).y)-75) for i in range(o.PointCount())]
shell=[tuple(i) for i in g['inner']]
slots=[]
for item in g['m2']:
 x,y=item['center'];w,h=item['size'];slots.append([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)])
assert len(slots)==5
def span(poly,q):
 vals=[]
 for a,z in zip(poly,poly[1:]+poly[:1]):
  if abs(z[1]-a[1])<1e-9:
   if abs(q-a[1])<1e-9:vals.extend([a[0],z[0]])
  elif min(a[1],z[1])-1e-9<=q<=max(a[1],z[1])+1e-9:
   vals.append(a[0]+(z[0]-a[0])*(q-a[1])/(z[1]-a[1]))
 return (min(vals),max(vals)) if vals else None
def orientation(poly,axis,sign):
 return [(sign*e[axis],e[1-axis]) for e in poly]
# Existing 2 mm wall; keep .50 nominal mechanical gap to shell and .30 to PCB/drive.
# Not fabrication or insulation approval. Bare PCB outline and drive envelopes only.
wallgap=.5;obsgap=.3
K=390 # Aurubis soft Cu-ETP reference (W/m/K), no interface losses
L=17.5 # nominal center Z31.5 lower VC to Z49 lid
@lru_cache(None)
def oriented(axis,sign,drive_only=False):
 walls=orientation(shell,axis,sign)
 ob=[orientation(i,axis,sign) for i in (slots if drive_only else [outer]+slots)]
 qs=tuple(sorted({y for poly in [walls]+ob for _,y in poly}))
 return walls,ob,qs
@lru_cache(None)
def spans(axis,sign,q,drive_only=False):
 walls,ob,_=oriented(axis,sign,drive_only)
 w=span(walls,q)
 o=[z[1] for poly in ob if (z:=span(poly,q)) is not None]
 return (w[1] if w else None,max(o) if o else None)
def fit(axis,sign,lo,hi,drive_only=False):
 _,_,vertices=oriented(axis,sign,drive_only)
 qs=[lo,hi,*[y for y in vertices if lo<y<hi]]
 v=[spans(axis,sign,q,drive_only) for q in qs]
 if any(z[0] is None for z in v):return 0.,None,None
 shell_lim=min(z[0] for z in v)-wallgap
 obs=[z[1] for z in v if z[1] is not None]
 if not obs:return 0.,None,None
 obs_lim=max(obs)+obsgap
 return max(0.,shell_lim-obs_lim),shell_lim,obs_lim
def calc(axis,lo,hi):
 a=fit(axis,1,lo,hi);b=fit(axis,-1,lo,hi);w=hi-lo
 m=(a[0]+b[0])*w
 return {'axis':'XY'[axis],'lo':lo,'hi':hi,'length_mm':w,'side_plus_t_mm':a[0],
 'side_minus_t_mm':b[0],'combined_ideal_cross_section_mm2':m,'ideal_bulk_G_W_per_K':K*m/1000/L,
 'two_2mm_bars_clear_nominal':a[0]>=2 and b[0]>=2}
centered=[calc(axis,-n/2,n/2) for axis in [0,1] for n in [20,40,60,70,80,90,100]]
# Exact polygon extremum for each candidate, 1 mm step on candidate start and length.
# Not optimization of arbitrary curved rails or variable thickness.
# Centred candidates plus max over physically plausible common straight spans.
best=[]
for axis in [0,1]:
 cand=[calc(axis,start,start+n) for n in range(20,111) for start in range(-60,61-n)]
 best.append(max(cand,key=lambda i:i['ideal_bulk_G_W_per_K']))
design_scan=[]
for axis in [0,1]:
 a=fit(axis,1,-35,35);b=fit(axis,-1,-35,35)
 da=fit(axis,1,-35,35,True);db=fit(axis,-1,-35,35,True)
 design_scan.append({'axis':'XY'[axis], 'length_mm':70,
 'two_2mm_ideal_bulk_G_W_per_K':K*2*2*70/1000/L,
 'required_nominal_extra_side_space_mm':[max(0,2-a[0]),max(0,2-b[0])],
 'drive_envelope_only_side_space_mm':[da[0],db[0]],
 'drive_only_is_not_board_fit':True})
assert len(outer)>=26 and all(x['ideal_bulk_G_W_per_K']>=0 for x in centered+best)
res={'platform':d['platform'],'pcb_outer_vertices':len(outer),'nominal_drive_envelopes':len(slots),
'wall_gap_mm':wallgap,'board_drive_gap_mm':obsgap,'ideal_copper_K_W_mK':K,'nominal_path_mm':L,
'centered':centered,'best_straight_grid_scan':best,'two_2mm_design_screen':design_scan,'required_bulk_area_for_6_W_K_mm2':6*L*1000/K}
print(json.dumps(res,ensure_ascii=False,indent=2,sort_keys=True))

if '--svg' in sys.argv:
 def pts(poly):return ' '.join(f'{382+5*x:.3f},{392+5*y:.3f}' for x,y in poly)
 a=fit(0,1,-35,35);b=fit(0,-1,-35,35)
 # two 2 mm bars with nominal shell gap, on the two vertical sides.
 plus=[(a[1]-2,-35),(a[1],-35),(a[1],35),(a[1]-2,35)]
 minus=[(-b[1],-35),(-b[1]+2,-35),(-b[1]+2,35),(-b[1],35)]
 body=['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="760" viewBox="0 0 1100 760">',
 '<rect width="1100" height="760" fill="#fff"/>','<g font-family="Noto Sans CJK SC, sans-serif" fill="#163042">',
 '<text x="40" y="42" font-size="26" font-weight="bold">SM128-L50 · 两侧铜热桥的实际盘板净空</text>']
 def poly(P,fill,stroke,sw=1,alpha=1):
  body.append(f'<polygon points="{pts(P)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{alpha}"/>')
 poly([tuple(i) for i in g['outer']],'#d8e2e8','#536c7a',2)
 poly(shell,'#fff','#486671',2)
 poly(outer,'#c8e4d6','#38846c',2,.92)
 for P in slots:poly(P,'#8dbce8','#376fa2',1.5,.9)
 poly(plus,'#e24b4b','#b82020',2,.84);poly(minus,'#e24b4b','#b82020',2,.84)
 for u,t in [(83,'实际 0.8mm M.2 盘板轮廓'),(125,'5个 SSD 联合占位（名义）'),(167,'两块 2mm × 70mm 热桥（冲突）')]:
  body.append(f'<text x="766" y="{u}" font-size="16">{t}</text>')
 for y,c in [(69,'#c8e4d6'),(111,'#8dbce8'),(153,'#e24b4b')]:
  body.append(f'<rect x="735" y="{y}" width="22" height="18" rx="2" fill="{c}" stroke="#49606c"/>')
 for y,t,ss in [(240,'现行盘板侧边净空',f'{a[0]:.2f} mm / 侧'),(322,'两侧铜桥名义需求','2 mm / 侧'),(404,'实际仍需释放的空间',f'{max(0,2-a[0]):.2f} mm / 侧'),(486,'仅铜体理想导热能力',f'{calc(0,-35,35)["ideal_bulk_G_W_per_K"]:.2f} W/K（现有间隙）'),(568,'热网络敏感性目标','6 W/K（含实际界面）')]:
  body.append(f'<text x="750" y="{y}" font-size="17" fill="#526475">{t}</text>')
  body.append(f'<text x="750" y="{y+34}" font-size="26" font-weight="bold">{ss}</text>')
 body.append('<text x="750" y="656" font-size="15" fill="#aa3030">不改盘板、不能硬塞铜桥。</text>')
 body.append('<text x="750" y="682" font-size="14">图为当前真实板框及名义盘体几何投影。</text>')
 body.append('<text x="750" y="706" font-size="14">未计排线、绝缘、TIM、固定及加工公差。</text>')
 body.extend(['</g>','</svg>'])
 out=R/'cooling-dock/figures/sm128-bridge-clearance.svg'
 out.write_text('\n'.join(body)+'\n',encoding='utf-8')

if '--svg-y' in sys.argv:
 def pts(poly):return ' '.join(f'{382+5*x:.3f},{392+5*y:.3f}' for x,y in poly)
 a=fit(1,1,-35,35);b=fit(1,-1,-35,35)
 plus=[(-35,a[1]-2),(35,a[1]-2),(35,a[1]),(-35,a[1])]
 minus=[(-35,-b[1]),(35,-b[1]),(35,-b[1]+2),(-35,-b[1]+2)]
 assert a[0]>=2 and b[0]>=2
 body=['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="760" viewBox="0 0 1100 760">',
 '<rect width="1100" height="760" fill="#fff"/>','<g font-family="Noto Sans CJK SC, sans-serif" fill="#163042">',
 '<text x="40" y="42" font-size="26" font-weight="bold">SM128-L50 · M.2 A1 盘板前后铜热桥预留</text>']
 def poly(P,fill,stroke,sw=1,alpha=1):
  body.append(f'<polygon points="{pts(P)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{alpha}"/>')
 poly([tuple(i) for i in g['outer']],'#d8e2e8','#536c7a',2)
 poly(shell,'#fff','#486671',2)
 poly(outer,'#c8e4d6','#38846c',2,.92)
 for P in slots:poly(P,'#8dbce8','#376fa2',1.5,.9)
 # Draw genuine top-level service footprint bounds directly from PCB.
 for f in board.GetFootprints():
  if f.GetPadCount():continue
  q=f.GetBoundingBox(False,False)
  x0,y0,x1,y1=[p.ToMM(v)-75 for v in (q.GetLeft(),q.GetTop(),q.GetRight(),q.GetBottom())]
  poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],'#dfb57b','#876138',1.0,.8)
 poly(plus,'#d1a65b','#94702b',2,.95);poly(minus,'#d1a65b','#94702b',2,.95)
 # Rail ends are open candidates for flex route; no actual flex is asserted.
 for x,y in [(-35,-61.5),(35,-61.5)]:
  body.append(f'<circle cx="{382+5*x}" cy="{392+5*y}" r="6" fill="none" stroke="#b73232" stroke-width="2"/>')
 for u,t in [(83,'真实 A1 盘板轮廓'),(125,'5个 SSD 联合占位（名义）'),(167,'两块 2mm × 70mm 热桥（占位）'),(209,'待定接口及电源器件包络')]:
  body.append(f'<text x="766" y="{u}" font-size="16">{t}</text>')
 for y,c in [(69,'#c8e4d6'),(111,'#8dbce8'),(153,'#d1a65b'),(195,'#dfb57b')]:
  body.append(f'<rect x="735" y="{y}" width="22" height="18" rx="2" fill="{c}" stroke="#49606c"/>')
 for y,t,v in [(277,'真实 Y 向 PCB 边缘最大铜桥厚',f'{a[0]:.2f} mm / 侧'),(354,'两侧铜桥候选截面','2 mm × 70 mm / 侧'),(431,'预留后名义附加净空',f'{a[0]-2:.2f} mm / 侧'),(508,'仅铜体理想 G','6.24 W/K（非实测）')]:
  body.append(f'<text x="750" y="{y}" font-size="17" fill="#526475">{t}</text>')
  body.append(f'<text x="750" y="{y+34}" font-size="24" font-weight="bold">{v}</text>')
 body.append('<text x="750" y="601" font-size="15" fill="#aa3030">红圈：热桥端部须验证排线转弯。</text>')
 body.append('<text x="750" y="630" font-size="14">热桥未加工出模，实际柔板未选型。</text>')
 body.append('<text x="750" y="656" font-size="14">不等于完整装配、压力或热阻验证。</text>')
 body.extend(['</g>','</svg>'])
 out=R/'cooling-dock/figures/sm128-bridge-clearance-a1.svg'
 out.write_text('\n'.join(body)+'\n',encoding='utf-8')
