"""A6 nominal 3-layer stack with actual native PCB curves and VC envelopes.
No manufactured VC construction or completed FPC/hardware qualification.
"""
from pathlib import Path
import json, math
import cadquery as cq
R=Path(__file__).resolve().parents[2];H=Path(__file__).resolve().parent
G=json.loads((R/'storage/pcb/m2-a6-native-geometry.json').read_text())
A5=json.loads((R/'storage/pcb/m2-a5-native-geometry.json').read_text())
system=json.loads((R/'mechanical/geometry.json').read_text())
cfg=json.loads((R/'design.json').read_text())
assert sum(cfg['stack_bottom_to_top_mm'].values())==46
def edge(k,q,z):
    v=[cq.Vector(*xy,z) for xy in q]
    if k=='line':return cq.Edge.makeLine(*v)
    if k=='arc':return cq.Edge.makeThreePointArc(*v)
    if k=='bezier':return cq.Edge.makeBezier(v)
    raise ValueError(k)
def key(v):return tuple(round(vv,6) for vv in v)
def loops(data):
    todo=[(k,q) for k,q in data['native_edges']];result=[]
    while todo:
        group=[todo.pop()];target=key(group[0][1][0]);end=key(group[0][1][-1])
        while end!=target:
            i=next(i for i,(k,q) in enumerate(todo) if key(q[0])==end or key(q[-1])==end)
            k,q=todo.pop(i)
            if key(q[0])!=end:q=q[::-1]
            group.append((k,q));end=key(q[-1])
        result.append(group)
    result.sort(key=lambda l:-sum(k=='bezier' for k,q in l));return result
L=loops(G);L5=loops(A5)
assert len(L)==5 and len(L5)==7 and sum(k=='bezier' for k,q in L[0])==69
def wires(loops,z):return [cq.Wire.assembleEdges([edge(k,q,z) for k,q in l]) for l in loops]
def board(z):
    w=wires(L,z);assert all(q.IsClosed() and q.isValid() for q in w)
    s=cq.Solid.extrudeLinear(w[0],w[1:],cq.Vector(0,0,.8))
    assert s.isValid() and len(s.Solids())==1;return s
def box(x0,y0,z0,w,d,h):return cq.Solid.makeBox(w,d,h,cq.Vector(x0,y0,z0))
def rounded(x0,y0,x1,y1,r,z,h):
    v=lambda x,y:cq.Vector(x,y,z);rr=r*math.sqrt(.5)
    e=[cq.Edge.makeLine(v(x0+r,y0),v(x1-r,y0)),cq.Edge.makeThreePointArc(v(x1-r,y0),v(x1-r+rr,y0+r-rr),v(x1,y0+r)),
       cq.Edge.makeLine(v(x1,y0+r),v(x1,y1-r)),cq.Edge.makeThreePointArc(v(x1,y1-r),v(x1-r+rr,y1-r+rr),v(x1-r,y1)),
       cq.Edge.makeLine(v(x1-r,y1),v(x0+r,y1)),cq.Edge.makeThreePointArc(v(x0+r,y1),v(x0+r-rr,y1-r+rr),v(x0,y1-r)),
       cq.Edge.makeLine(v(x0,y1-r),v(x0,y0+r)),cq.Edge.makeThreePointArc(v(x0,y0+r),v(x0+r-rr,y0+r-rr),v(x0+r,y0))]
    return cq.Solid.extrudeLinear(cq.Wire.assembleEdges(e),[],cq.Vector(0,0,h))
def vol(a,b):return round(a.intersect(b).Volume(),8)
def dist(a,b):return round(a.distance(b),6)
def vc(z,upper):
    # Existing G4 exterior curve as reference. Front service strip is omitted
    # from all three VP envelopes, avoiding underside electronics and FPC.
    rim=wires(L5,z)[0]
    v=cq.Solid.extrudeLinear(rim,[],cq.Vector(0,0,2))
    v=v.cut(box(-65,-65,z-.1,130,15.75,2.2)) # front edge at -49.25
    if upper:v=v.cut(rounded(36.9,44.9,53.1,54.6,1.1,z-.1,2.2))
    assert v.isValid() and len(v.Solids())==1;return v
boards=[board(z) for z in (32,38,44)]
plates=[vc(z,i!=0) for i,z in enumerate((30,36,42))]
bridge=rounded(37,45,53,54.5,1,32,16)
p7=cq.importers.importStep(str(R/'mechanical/enclosure/P7/SM128-P7-fit-study.step')).solids().vals()
assert len(p7)==4
bb=[vol(s,bridge) for s in boards];bg=[dist(s,bridge) for s in boards]
assert bb==[0]*3 and min(bg)>=.9999
pv=[vol(s,bridge) for s in plates];pg=[dist(s,bridge) for s in plates]
assert pv==[0]*3 and pg[0]==0 and min(pg[1:])>=.0999
pm=[[vol(s,b) for b in boards] for s in plates];assert all(v==0 for row in pm for v in row)
shell=[[vol(s,b) for b in p7] for s in boards+plates+[bridge]];assert all(v==0 for row in shell for v in row)
dr=[]
for z in (32,38,44):
 for d in system['m2']:
    x,y=d['center'];w,h=d['size'];ref=box(x-w/2,y-h/2,z,w,h,4)
    dr.append({'overlap_mm3':vol(ref,bridge),'gap_mm':dist(ref,bridge)})
assert len(dr)==12 and all(v['overlap_mm3']==0 for v in dr)
A=bridge.Volume()/16;cond=390*A/1000/16
asm=cq.Assembly(name='SM128-L50 A6 three-layer nominal thermal stack')
for i,s in enumerate(boards):asm.add(s,name=f'A6_actual_carrier_{i+1}',color=cq.Color(.1,.4,.25))
for i,s in enumerate(plates):asm.add(s,name=f'VC_2mm_nominal_envelope_{i+1}',color=cq.Color(.69,.48,.28))
asm.add(bridge,name='external_copper_bridge',color=cq.Color(.83,.4,.12))
dst=H/'A6-three-layer-stack.step';asm.save(str(dst))
parts=cq.importers.importStep(str(dst)).solids().vals()
assert len(parts)==7 and all(s.isValid() for s in parts)
assert sorted(round(s.Volume(),5) for s in parts)==sorted(round(s.Volume(),5) for s in boards+plates+[bridge])
print(json.dumps({'nominal_platform_mm':[128,128,50],'carrier_nominal_mm':[97,122,.8],'carrier_z_mm':[32,38,44],
 'vc_z_span_mm':[[30,32],[36,38],[42,44]],'drive_z_span_mm':[[32,36],[38,42],[44,48]],
 'carrier_nominal_native_bezier':69,'board_bridge_overlap_mm3':bb,'board_bridge_gap_mm':bg,'VC_bridge_overlap_mm3':pv,'VC_bridge_gap_mm':pg,
 'VC_board_overlap_mm3':pm,'P7_shell_board_and_USB_overlap_mm3':shell,'drive_envelope_checks':dr,
 'external_bridge_mm':[16,9.5,16,1],'ideal_copper_only_conductance_W_K':round(cond,6),'ideal_copper_only_delta_30W_K':round(30/cond,6),
 'vc_front_service_edge_y_mm':-49.25,'vc_geometries_are_custom_envelope_not_manufacturer_parts':True,
 'three_data_FPC_not_designed':True,'four_mm_full_bay_fit_not_qualified':True,'step_reopened_solids':7},indent=2,sort_keys=True))
