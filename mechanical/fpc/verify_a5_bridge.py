"""A5: exact KiCad native curve readback, 2-board copper bridge & local clearance.
The copper block replaces the two obsolete A2 side rails; VC and TIM interfaces
must be designed, not machined out of a sealed vapor chamber.
"""
import json, math
from pathlib import Path
import cadquery as cq
R=Path(__file__).resolve().parents[2]; H=Path(__file__).resolve().parent
G=json.loads((R/'storage/pcb/m2-a5-native-geometry.json').read_text())
system=json.loads((R/'mechanical/geometry.json').read_text())
def edge(k,q,z):
    v=[cq.Vector(*xy,z) for xy in q]
    if k=='line':return cq.Edge.makeLine(*v)
    if k=='arc':return cq.Edge.makeThreePointArc(*v)
    if k=='bezier':return cq.Edge.makeBezier(v)
    raise ValueError(k)
def key(v):return tuple(round(vv,6) for vv in v)
def loops():
    todo=[(k,q) for k,q in G['native_edges']]
    result=[]
    while todo:
        group=[todo.pop()]
        target=key(group[0][1][0]); end=key(group[0][1][-1])
        while end!=target:
            i=next(i for i,(k,q) in enumerate(todo) if key(q[0])==end or key(q[-1])==end)
            k,q=todo.pop(i)
            if key(q[0])!=end:q=q[::-1]
            group.append((k,q));end=key(q[-1])
        result.append(group)
    assert len(result)==7
    result.sort(key=lambda l:-sum(k=='bezier' for k,q in l))
    assert sum(k=='bezier' for k,q in result[0])==121
    return result
L=loops()
def board(z):
    wires=[cq.Wire.assembleEdges([edge(k,q,z) for k,q in l]) for l in L]
    assert all(w.IsClosed() and w.isValid() for w in wires)
    s=cq.Solid.extrudeLinear(wires[0],wires[1:],cq.Vector(0,0,.8))
    assert s.isValid() and len(s.Solids())==1
    return s
def rounded(x0,y0,x1,y1,r,z,h):
    v=lambda x,y:cq.Vector(x,y,z)
    rr=r*math.sqrt(.5)
    E=[cq.Edge.makeLine(v(x0+r,y0),v(x1-r,y0)),cq.Edge.makeThreePointArc(v(x1-r,y0),v(x1-r+rr,y0+r-rr),v(x1,y0+r)),
       cq.Edge.makeLine(v(x1,y0+r),v(x1,y1-r)),cq.Edge.makeThreePointArc(v(x1,y1-r),v(x1-r+rr,y1-r+rr),v(x1-r,y1)),
       cq.Edge.makeLine(v(x1-r,y1),v(x0+r,y1)),cq.Edge.makeThreePointArc(v(x0+r,y1),v(x0+r-rr,y1-r+rr),v(x0,y1-r)),
       cq.Edge.makeLine(v(x0,y1-r),v(x0,y0+r)),cq.Edge.makeThreePointArc(v(x0,y0+r),v(x0+r-rr,y0+r-rr),v(x0+r,y0))]
    return cq.Solid.extrudeLinear(cq.Wire.assembleEdges(E),[],cq.Vector(0,0,h))
def fmt(x):return round(x,6)
def vol(a,b):return fmt(a.intersect(b).Volume())
def dist(a,b):return fmt(a.distance(b))
old=cq.importers.importStep(str(H/'A4-local-flex.step')).solids().vals()
p7=cq.importers.importStep(str(R/'mechanical/enclosure/P7/SM128-P7-fit-study.step')).solids().vals()
assert len(old)==10 and len(p7)==4
carriers=[board(z) for z in (33,42)]
# 0.5 mm radial nominal clearance; interfaces: lower VC top z=33, lid underside z=48.
metal=rounded(34.5,45,50.5,54.5,1,33,15)
assert metal.isValid()
obso=[ [vol(a,b) for b in old[2:4]] for a in carriers]
other=[[vol(a,b) for b in old[4:]+p7] for a in carriers]
new=[vol(a,metal) for a in carriers]
gap=[dist(a,metal) for a in carriers]
clearance=[dist(metal,b) for b in p7]
assert all(v>0 for row in obso for v in row),obso
assert all(v==0 for row in other for v in row),(other)
assert new==[0,0] and min(gap)>=.4999,(new,gap)
assert all(vol(metal,b)==0 for b in old[4:]+p7)
# Five drive envelopes from design, not KiCad display-only drive rectangles.
dr=[]
for z in (33,42):
 for d in system['m2']:
    x,y=d['center'];w,h=d['size']
    s=cq.Solid.makeBox(w,h,4,cq.Vector(x-w/2,y-h/2,z))
    dr.append({'overlap_mm3':vol(s,metal),'gap_mm':dist(s,metal)})
assert all(x['overlap_mm3']==0 and x['gap_mm']>=.99 for x in dr),dr
# Actual PCB hole to outer perimeter nominal ligament (native wires).
outer=cq.Wire.assembleEdges([edge(k,q,33) for k,q in L[0]])
hole=next(l for l in L[1:] if abs(min(q[0][0] for k,q in l)-34)<.01 and abs(min(q[0][1] for k,q in l)-44.5)<.01)
hw=cq.Wire.assembleEdges([edge(k,q,33) for k,q in hole])
ligament=dist(outer,hw)
assert ligament>1.5,ligament
asm=cq.Assembly(name='SM128 A5 local solid copper bridge')
for i,a in enumerate(carriers):asm.add(a,name=f'A5_carrier_{i+1}',color=cq.Color(.1,.4,.25))
asm.add(metal,name='through_board_copper_bridge',color=cq.Color(.76,.45,.21))
for s,n in zip(old[4:],['lower_flex','lower_stiffener','upper_flex','upper_stiffener','lower_mate','upper_mate']):
 asm.add(s,name=n,color=cq.Color(.92,.65,.1) if 'flex' in n else cq.Color(.36,.29,.18))
dst=H/'A5-local-bridge.step';asm.save(str(dst))
parts=cq.importers.importStep(str(dst)).solids().vals()
assert len(parts)==9 and all(s.isValid() for s in parts)
assert sorted(fmt(s.Volume()) for s in parts)==sorted(fmt(s.Volume()) for s in carriers+[metal]+old[4:])
A=metal.Volume()/15; conductance=390*A/1000/15
res={'native_edge_loops':len(L),'native_bezier_edges_each_board':121,'board_z_mm':[33,42],'board_volumes_mm3':[fmt(s.Volume()) for s in carriers],
     'old_rails_overlap_removed_from_A5_assembly_mm3':obso,'new_bridge_dims_mm':[16,9.5,15,1],'new_bridge_nominal_board_gap_mm':gap,'new_bridge_to_board_overlap_mm3':new,
     'board_to_other_A4_parts_and_P7_solids_overlap_mm3':other,'bridge_nominal_P7_part_distances_mm':clearance,'drive_envelope_checks':dr,'hole_to_outer_ligament_mm':ligament,
     'copper_cross_section_mm2':fmt(A),'ideal_copper_only_conductance_W_K':fmt(conductance),'ideal_copper_only_delta_T_at_30W_K':fmt(30/conductance),
     'reopened_solids':len(parts),'VC_contact_and_insulation_not_qualified':True}
print(json.dumps(res,indent=2,sort_keys=True))
