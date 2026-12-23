"""Nominal 3D flex exit gate, actual PCB outline read from verify_m2_a2.py.
No copper or vapor chamber construction represented. All dimensions mm.
Run with CadQuery / Python; geometry report is from the actual KiCad readback.
"""
import json, math, pathlib
import cadquery as cq
R=pathlib.Path(__file__).resolve().parents[2]; HERE=pathlib.Path(__file__).resolve().parent
g=json.loads((R/'mechanical/geometry.json').read_text())
geo=json.loads((R/'storage/pcb/m2-a2-geometry.json').read_text())
T=.15; WIDTH=12; X=-44; Y0=-55.6; END=29.8
def prism(poly,z,h):
    return cq.Workplane('XY').workplane(offset=z).polyline([tuple(p) for p in poly]).close().extrude(h).val()
def box(x0,x1,y0,y1,z0,z1):
    return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
def pcb(d,z):
    b=prism(d['outer'],z,.8)
    for hole in d['holes']:b=b.cut(prism(hole,z-.1,1))
    assert b.isValid()
    return b
def flex(top,rad):
    z=top+2+T/2; zc=z-rad
    wp=cq.Workplane('YZ',origin=(X-WIDTH/2,0,0))
    A=rad+T/2; B=rad-T/2; h=math.sqrt(.5)
    v=(wp.moveTo(-54.8,z+T/2).lineTo(Y0,z+T/2)
       .threePointArc((Y0-A*h,zc+A*h),(Y0-A,zc)).lineTo(Y0-A,END)
       .lineTo(Y0-B,END).lineTo(Y0-B,zc)
       .threePointArc((Y0-B*h,zc+B*h),(Y0,z-T/2)).lineTo(-54.8,z-T/2)
       .close().extrude(WIDTH).val())
    # Plug carrier, narrow only before bend, width/trace count are not a SI claim.
    p=[(X-9.75,-50.95),(X+9.75,-50.95),(X+9.75,-54.15),
       (X+6,-54.8),(X-6,-54.8),(X-9.75,-54.15)]
    tab=prism(p,z-T/2,T)
    st=box(X-9.75,X+9.75,-54.15,-50.95,z+T/2,z+T/2+.5)
    f=v.fuse(tab)
    assert f.isValid() and st.isValid()
    return f,st
def inter(a,b):return round(a.intersect(b).Volume(),8)
def minshell_xy(x0,x1,y0,y1):
    return -max(a*x+b*y+c for a,b,c in g['inner_planes'] for x in (x0,x1) for y in (y0,y1))
def tabclear():
    poly=[(X-9.75,-50.95),(X+9.75,-50.95),(X+9.75,-54.15),
          (X+6,-54.8),(X-6,-54.8),(X-9.75,-54.15)]
    return -max(a*x+b*y+c for a,b,c in g['inner_planes'] for x,y in poly)
def span(poly,x):
    vs=[]
    for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
        if a==c:
            if abs(a-x)<1e-9:vs.extend((b,d))
        elif min(a,c)<=x<=max(a,c):
            vs.append(b+(d-b)*(x-a)/(c-a))
    return min(vs),max(vs)
def rail():
    # Use exact A1 shell/board spans for unchanged x=-35..35.
    pp=g['inner'];xs=[-35,35]+[v[0] for v in pp if -35<v[0]<35]
    edge=max(span(pp,x)[0] for x in xs)+.5
    # front strip outward face at edge; inward +2.0
    return edge,edge+2
fronto,fronti=rail()
br=[box(-35,35,fronto,fronti,31.5,49),
    box(-35,35,-fronti,-fronto,31.5,49)]
a1=[pcb(geo['A1'],z) for z in (33,42)]
a2=[pcb(geo['A2'],z) for z in (33,42)]
flexes=[];stiffs=[];mates=[]
for top,r in ((33.8,2.0),(42.8,2.7)):
    f,s=flex(top,r);flexes.append(f);stiffs.append(s)
    mates.append(box(X-9.3,X+9.3,-52.55-1.69,-52.55+1.69,top,top+2))
# Local VC envelope within the cable passage. A full-width legacy envelope
# is deliberately not treated as actual chamber drawing.
local_full=[box(-51,-36.5,-59,-55.2,z,z+3) for z in (30,39)]
# Required manufacture-time keepout extends past the two outer bend/column edges.
keep=box(-51,-36.5,-59.0,-55.2,29.8,45.0)
# Each column is inside keepout at VC elevations, including .4mm lateral margin.
cols=[box(-50, -38,Y0-r-T/2,Y0-r+T/2,END,top+2+T/2-r) for top,r in ((33.8,2.0),(42.8,2.7))]
result={'status':'nominal_local_gate_only','width_mm':WIDTH,'thickness_mm':T,'bend_radius_mm':[2.0,2.7],
    'bend_ratio_R_over_T':[round(v/T,4) for v in (2,2.7)],
    'stiffener_mm':[19.5,3.2,.5],'bend_start_after_stiffener_mm':round(abs(Y0-(-54.15)),4),
    'neck_transition_to_bend_mm':round(abs(Y0-(-54.8)),4),
    'rail_front_y_bounds_mm':[round(fronto,6),round(fronti,6)],
    'old_A1_pcb_intersections_mm3':[[inter(f,b) for b in a1] for f in flexes],
    'new_A2_pcb_intersections_mm3':[[inter(f,b) for b in a2] for f in flexes],
    'flex_to_rail_intersections_mm3':[[inter(f,b) for b in br] for f in flexes],
    'flex_to_flex_intersection_mm3':inter(*flexes),
    'upper_column_to_lower_column_min_mm':round(cols[0].distance(cols[1]),6),
    'vertical_column_inner_wall_clearance_mm':[round(minshell_xy(-50,-38,Y0-r-T/2,Y0-r+T/2),6) for r in (2.,2.7)],
    'solid_flex_to_inner_wall_clearance_mm':[round(min(tabclear(),minshell_xy(-50,-38,Y0-r-T/2,-54.8)),6) for r in (2.,2.7)],
    'mated_connector_nominal_envelope_mm':[18.6,3.38,2.0],
    'mated_connector_intersection_with_flex_mm3':[inter(f,b) for f,b in zip(flexes,mates)],
    'actual_two_layer_board_solid_volumes_mm3':[round(b.Volume(),6) for b in a2],
    'uncut_local_VC_envelope_intersections_mm3':[[inter(f,b) for b in local_full] for f in flexes],
    'required_VC_keepout_box_mm':[[-51,-36.5],[-59.0,-55.2]],
    'vertical_column_end_z_mm':END,'mainboard_endpoints_resolved':False,
    'VC_notch_is_required_not_existing':True}
assert all(v==0 for row in result['new_A2_pcb_intersections_mm3'] for v in row)
assert all(v==0 for row in result['flex_to_rail_intersections_mm3'] for v in row)
assert result['flex_to_flex_intersection_mm3']==0
assert all(v==0 for v in result['mated_connector_intersection_with_flex_mm3'])
assert min(result['vertical_column_inner_wall_clearance_mm'])>0.5
assert min(result['solid_flex_to_inner_wall_clearance_mm'])>0.5
assert any(v>0 for row in result['old_A1_pcb_intersections_mm3'] for v in row)
# Actual Z section intersection of flex and nominal uncut VC envelope
# must disappear if supplier produces the required notch.
assert any(v>0 for row in result['uncut_local_VC_envelope_intersections_mm3'] for v in row)
(HERE/'route-gate.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
asm=cq.Assembly(name='SM128 A2 local FPC passage study')
for i,b in enumerate(a2): asm.add(b,name=f'actual_carrier_{i+1}',color=cq.Color(.10,.40,.25))
for i,b in enumerate(br):asm.add(b,name=f'candidate_copper_bridge_{i+1}',color=cq.Color(.76,.45,.21))
for i,(f,s) in enumerate(zip(flexes,stiffs)):
    asm.add(f,name=f'flex_arm_{i+1}_nominal',color=cq.Color(.92,.65,.10))
    asm.add(s,name=f'plug_stiffener_{i+1}_nominal',color=cq.Color(.36,.29,.18))
for i,m in enumerate(mates):asm.add(m,name=f'2mm_mated_connector_catalog_envelope_{i+1}',color=cq.Color(.15,.19,.22))
# Keepout is a separate reference solid, not extra part in assembly.
asm.save(str(HERE/'A2-local-flex.step'))
cq.exporters.export(keep,str(HERE/'required-VC-keepout.step'))
for path,n in [(HERE/'A2-local-flex.step',10),(HERE/'required-VC-keepout.step',1)]:
    solids=cq.importers.importStep(str(path)).solids().vals()
    assert len(solids)==n and all(s.isValid() and s.Volume()>0 for s in solids),(path,len(solids))
print(json.dumps(result,indent=2))
