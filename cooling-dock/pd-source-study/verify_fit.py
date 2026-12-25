#!/usr/bin/env python3
"""Native CAD check: exact body envelopes against all 93 existing originals.
Original PD service placeholder overlaps the replacement by definition. Other parts not modified.
"""
import cadquery as cq,pathlib,sys,json,hashlib
R=pathlib.Path(__file__).resolve().parent
src=pathlib.Path(sys.argv[1]);A=cq.Assembly.load(str(src),'XBF');old={n:o.obj.moved(o.loc) for n,o in A.objects.items() if o.obj is not None}
def box(x,y,z,dx,dy,dz):return cq.Workplane().box(dx,dy,dz,centered=False).translate((x,y,z)).val()
def bb(g):
 b=g.BoundingBox();return [b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]
def overlap(a,b):
 x=a.BoundingBox();y=b.BoundingBox()
 if x.xmax<=y.xmin or x.xmin>=y.xmax or x.ymax<=y.ymin or x.ymin>=y.ymax or x.zmax<=y.zmin or x.zmin>=y.zmax:return 0
 return a.intersect(b).Volume()
def test(g,skip=()):
 hit={}
 for n,h in old.items():
  if n in skip:continue
  v=overlap(g,h)
  if v>.001:hit[n]=v
 return hit
# conservative whole vertical-stage max envelope; board + 12.6mm tallest cap 14.2mm.
pwr_board=box(56,150,23,75,1.6,55)
pwr_max=box(56,150,23,75,14.2,55)
pw=json.loads((R/'parts.json').read_text())
body={}
for a in pw:
 if not a['h']:continue
 w,d,h=a['w'],a['d'],a['h']
 g=box(56+a['x']-w/2,151.6,23+a['y']-d/2,w,h,d)
 body[a['ref']]=g
# Panel orientation: world Y=112+local x; world X=14-local y. Mating face X2.9 inside existing aperture.
panel_board=box(3.5,112,15.07,10.5,26,1.6)
pn=json.loads((R/'panel-parts.json').read_text());panel={}
for a in pn:
 if not a['h']:continue
 w,d,h=a['w'],a['d'],a['h'];g=box(14-a['y']-d/2,112+a['x']-w/2,15.07-h if a.get('side')=='B' else 16.67,d,w,h)
 panel[a['ref']]=g
def within(g,h):
 a,b=bb(g),bb(h);return all(a[i]>=b[i]-1e-7 and a[i+3]<=b[i+3]+1e-7 for i in range(3))
assert all(within(g,pwr_max) for g in body.values())
panel_max=box(3.5,112,13.32,10.5,26,1.75+1.6+3.26)
assert all(within(g,panel_max) for k,g in panel.items() if k!='J1')
aux_max=box(35,143,12,24,16,6.0)
result={'native_sha256' :hashlib.sha256(src.read_bytes()).hexdigest(),'original_part_count':len(old),
'vertical_power_board_bounds':bb(pwr_board),'power_max_envelope_bounds':bb(pwr_max),'power_board_intersections':test(pwr_board),'power_envelope_intersections':test(pwr_max),
'power_body_envelopes_all_contained_in_checked_max':True,
'panel_board_bounds':bb(panel_board),'panel_board_intersections_except_PD_placeholder':test(panel_board,('PD_SERVICE_VOLUME',)),
'panel_body_intersections_except_PD_placeholder':{'panel_max':test(panel_max,('PD_SERVICE_VOLUME',)),'J1':test(panel['J1'],('PD_SERVICE_VOLUME',))},'aux_max_bounds':bb(aux_max),'aux_max_intersections':test(aux_max),
'panel_receptacle_envelope':bb(panel['J1']),
'LV_A1_disjoint':overlap(pwr_max,box(35,80,12,70,60,6))==0 and overlap(panel_board,box(35,80,12,70,60,6))==0,
'note':'Nominal only. Conservative max envelope has 1.15mm to QX main Y148.85, 0.8mm to suction tank Y165, 2mm to fan X133; no verified isolation/thermal/vibration margins. Original PD_SERVICE_VOLUME concept remains unchanged in official XBF. No harness or mounting validated. Body boxes only, not supplier STEP.'}
(R/'mechanical-fit.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
assert not result['power_board_intersections'] and not result['power_envelope_intersections']  and not result['panel_board_intersections_except_PD_placeholder'] and not any(result['panel_body_intersections_except_PD_placeholder'].values()) and not result['aux_max_intersections']
