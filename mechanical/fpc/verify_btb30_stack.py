"""A25 122 VC + three independent stepped rounded rectangles, three 2mm VC envelopes and three FPCs.

All PCB edges and mounting holes come from actual pcbnew readback. SSD package
shape uses explicitly nominal standard 2280 body, not manufacturer NAND CAD.
Vapor chambers are external solid envelopes with defined side interface,
not sealed internal structures or a qualified thermal model.
"""
from pathlib import Path
import json,math
import cadquery as cq
R=Path(__file__).resolve().parents[2];H=Path(__file__).resolve().parent
G=json.loads((R/'storage/pcb/m2-btb30-native-geometry.json').read_text())
geo=json.loads((R/'mechanical/geometry.json').read_text())
cfg=json.loads((R/'design.json').read_text())
host=json.loads((R/'electrical/mainboard/placement.json').read_text())
assert cfg['alternative_drive_boards']['m2']['independent_copper_bridges']['z_span_mm']==[30,48]
assert host['board_top_z_candidate_mm']==25.1
V=cq.Vector
def B(x0,y0,x1,y1,z,h):return cq.Solid.makeBox(x1-x0,y1-y0,h,V(x0,y0,z))
def C(x,y,r,z,h):return cq.Solid.makeCylinder(r,h,V(x,y,z))
def rr(x0,y0,x1,y1,r,z,h):
    v=lambda x,y:V(x,y,z);q=r*math.sqrt(.5)
    a=[cq.Edge.makeLine(v(x0+r,y0),v(x1-r,y0)),
       cq.Edge.makeThreePointArc(v(x1-r,y0),v(x1-r+q,y0+r-q),v(x1,y0+r)),
       cq.Edge.makeLine(v(x1,y0+r),v(x1,y1-r)),
       cq.Edge.makeThreePointArc(v(x1,y1-r),v(x1-r+q,y1-r+q),v(x1-r,y1)),
       cq.Edge.makeLine(v(x1-r,y1),v(x0+r,y1)),
       cq.Edge.makeThreePointArc(v(x0+r,y1),v(x0+r-q,y1-r+q),v(x0,y1-r)),
       cq.Edge.makeLine(v(x0,y1-r),v(x0,y0+r)),
       cq.Edge.makeThreePointArc(v(x0,y0+r),v(x0+r-q,y0+r-q),v(x0+r,y0))]
    # For an 8 wide R4 capsule, top/bottom 0-length lines do not exist.
    return cq.Solid.extrudeLinear(cq.Wire.assembleEdges(a),[],V(0,0,h))
def capsule(cx,z,h):
    # 8×100, semicircular R4 ends and 92mm straight sides.
    def v(x,y):return V(x,y,z)
    edges=[cq.Edge.makeLine(v(cx-4,-46),v(cx-4,46)),
           cq.Edge.makeThreePointArc(v(cx-4,46),v(cx,50),v(cx+4,46)),
           cq.Edge.makeLine(v(cx+4,46),v(cx+4,-46)),
           cq.Edge.makeThreePointArc(v(cx+4,-46),v(cx,-50),v(cx-4,-46))]
    return cq.Solid.extrudeLinear(cq.Wire.assembleEdges(edges),[],V(0,0,h))
def edge(k,q,z):
    p=[V(*a,z) for a in q]
    if k=='line':return cq.Edge.makeLine(*p)
    if k=='arc':return cq.Edge.makeThreePointArc(*p)
    if k=='bezier':return cq.Edge.makeBezier(p)
    raise ValueError(k)
def key(v):return tuple(round(x,6) for x in v)
def loops(data):
    todo=[(k,q) for k,q in data['native_edges']];res=[]
    while todo:
        l=[todo.pop()];start=key(l[0][1][0]);end=key(l[0][1][-1])
        while end!=start:
            i=next(i for i,(k,q) in enumerate(todo) if end in (key(q[0]),key(q[-1])))
            k,q=todo.pop(i)
            if key(q[0])!=end:q=q[::-1]
            l.append((k,q));end=key(q[-1])
        res.append(l)
    return sorted(res,key=lambda l:-max(abs(v) for k,q in l for pt in q for v in pt))
L=loops(G);assert len(L)==1
def board(z,h=.8):
    w=[cq.Wire.assembleEdges([edge(k,q,z) for k,q in l]) for l in L]
    for d in G['drills']:
        x,y=d['center'];w.append(cq.Wire.makeCircle(d['diameter_mm']/2,V(x,y,z),V(0,0,1)))
    assert all(q.IsClosed() and q.isValid() for q in w)
    s=cq.Solid.extrudeLinear(w[0],w[1:],V(0,0,h))
    assert s.isValid() and len(s.Solids())==1
    return s
def val(x):return round(x,6)
def vol(a,b):return val(a.intersect(b).Volume())
def dist(a,b):return val(a.distance(b))
def bounds(s):
    b=s.BoundingBox();return [val(v) for v in (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)]
boards=[board(z+.2) for z in (32,38,44)]
spacers=[board(z,.2) for z in (32,38,44)]
# Native original degree-seven G4 CAD spline, same law as enclosure source.
import sys,numpy as np
sys.path.insert(0,str(R/'mac-enclosure-profiles/source'))
from print_models import g4
from OCP.Geom import Geom_BSplineCurve
from OCP.TColgp import TColgp_Array1OfPnt
from OCP.TColStd import TColStd_Array1OfReal,TColStd_Array1OfInteger
from OCP.gp import gp_Pnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
def g4wire(width,offset,z):
    sc=width/127.;_,s,_=g4.transition_definition('mac-mini',offset/sc)
    poles=np.asarray(s.c)*sc; knots,mults=np.unique(s.t,return_counts=True)
    def et(q):
        poles=TColgp_Array1OfPnt(1,len(q));k=TColStd_Array1OfReal(1,len(knots));m=TColStd_Array1OfInteger(1,len(knots))
        for i,(x,y) in enumerate(q,1):poles.SetValue(i,gp_Pnt(x,y,z))
        for i,(x,y) in enumerate(zip(knots,mults),1):k.SetValue(i,float(x));m.SetValue(i,int(y))
        return cq.Edge(BRepBuilderAPI_MakeEdge(Geom_BSplineCurve(poles,k,m,s.k,False)).Edge())
    def rot(q,t):
        x,y=q;return [(x,y),(y,-x),(-x,-y),(-y,x)][t]
    edges=[]
    for t in range(4):
        first=[rot(p,t) for p in poles];second=[rot(p[::-1],t) for p in poles[::-1]]
        edges.extend((et(first),et(second),cq.Edge.makeLine(V(*second[-1],z),V(*rot(poles[0],(t+1)%4),z))))
    w=cq.Wire.assembleEdges(edges);assert w.isValid() and w.IsClosed()
    return w
def G4(w,offset,z,h):return cq.Solid.extrudeLinear(g4wire(w,offset,z),[],V(0,0,h))
# Complete 122 across-flats VC in each plate layer (true G4 original offset 3).
# Three independent bridge pieces. Each 0.65 x 46 mm outer rail is
# continuous across Z and has separate rounded rectangular bay wings.
wing_xy=[(-61.65,-37.5,-51.5,37.5),(51.5,-37.5,61.65,37.5),(-36.5,55.3,36.5,61.65)]
spine_xy=[(-61.65,-23,-61,23),(61,-23,61.65,23),(-23,61,23,61.65)]
def make_rr(box,z,h):
    x0,y0,x1,y1=box
    return rr(*box,min(x1-x0,y1-y0)*20/104,z,h)
spines=[make_rr(q,30,18) for q in spine_xy]
wings=[[make_rr(q,z,4) for z in (32,38,44)] for q in wing_xy]
bridges=[s.fuse(*w) for s,w in zip(spines,wings)]
assert all(len(b.Solids())==1 and b.isValid() for b in bridges)
assert all(vol(bridges[i],bridges[j])==0 for i,j in ((0,1),(0,2),(1,2)))
ring=cq.Compound.makeCompound(bridges)
assert all(c['side']=='F' for c in G['components'].values())
vcs=[G4(128,3,z,2) for z in (30,36,42)]
assert all(len(v.Solids())==1 and v.isValid() for v in vcs)
p7=cq.importers.importStep(str(R/'mechanical/enclosure/P7/SM128-A24-flush-inward-fit-study.step')).solids().vals()
assert len(p7)==4
shell=p7[0]
# Accurate sectional view through existing shell removes top cover and bottom area;
# unchanged production shell remains the actual P7 CAD used for all collision tests.
open_shell=shell.intersect(B(-70,-70,70,70,22,26))
assert len(open_shell.Solids())>=1
contacts=[]
for v in vcs:
    # Perimeter seam meeting ring; coincident CAD surfaces yield exact face intersection.
    contacts.append(val(v.intersect(ring).Area()))
assert all(vol(v,b)==0 for v in vcs for b in bridges)
assert all(vol(v,b)==0 for v in vcs for b in boards)
assert all(vol(v,b)==0 for v in bridges for b in boards)
assert min(dist(v,b) for v in bridges for b in boards)>=.49999
assert all(vol(v,shell)==0 for v in bridges+vcs+boards)
# Four actual 2280 outlines per layer with Ø3.5 notch and 0.8 PCB;
# illustrative NAND/controller envelopes are a nominal 3.7mm body stack
# (1.4 bottom + 0.8 PCB + 1.5 top), not a selected drive's measured CAD.
# Compare complete 24×88 reserved volume separately.
slots=[];drivecheck=[];sleevecheck=[]
for i,z in enumerate((32,38,44)):
    for j,d in enumerate(geo['m2']):
        x,y=d['center'];assert abs(y-10.8)<1e-6
        yc=y+40;seat=z+1.4
        card=B(x-11,y-40,x+11,y+40,seat,.8).cut(C(x,yc,1.75,seat-.1,1.0))
        bot=B(x-10.2,y-34,x+10.2,y+35,seat-1.4,1.4)
        top=B(x-10.2,y-34,x+10.2,y+35,seat+.8,1.5)
        sleeve=C(x,yc,2,z,1.4).cut(C(x,yc,1,z-.01,1.5))
        screw=C(x,yc,1,seat+.8-2,2).fuse(C(x,yc,2.25,seat+.8,.6))
        env=B(x-12,y-44,x+12,y+44,z,4)
        assert all(vol(card,g)==0 and vol(bot,g)==0 and vol(top,g)==0 for g in bridges)
        assert all(vol(env,g)==0 for g in bridges)
        assert vol(env,shell)==0
        assert vol(sleeve,boards[i])==0
        assert all(vol(sleeve,g)==0 for g in vcs)
        assert all(vol(screw,g)==0 for g in vcs)
        assert vol(sleeve,card)==0 and vol(screw,card)==0
        # Intended shank/thread mate: shank lies in bore; flange supports the notched card.
        assert all(vol(b,t)==0 for b in (bot,top) for t in (sleeve,screw))
        assert all(vol(q,v)==0 for q in (card,bot,top) for v in vcs)
        assert all(vol(q,boards[i])==0 and vol(q,spacers[i])==0 for q in (card,bot,top))
        slots.append((i,j,card,bot,top,sleeve,screw))
        drivecheck.append({'layer':i+1,'slot':j+1,'nominal_24x88_envelope_bridge_gap_mm':min(dist(env,b) for b in bridges),'conservative_24x88_overlap_mm3':sum(vol(env,b) for b in bridges),'actual_card_bridge_gap_mm':dist(card,ring),'nominal_envelope_shell_gap_mm':dist(env,shell),'reserved_package_mm':4,'illustrative_body_mm':3.7})
        sleevecheck.append({'layer':i+1,'slot':j+1,'VC_surface_mount_OD_mm':4,'PCB_drill_removed':True,'factory_solid_island_required':True,'nominal_screw_bottom_gap_from_VC_mm':dist(screw,vcs[i]),'sleeve_to_VC_overlap_mm3':vol(sleeve,vcs[i]),'sleeve_card_overlap_mm3':vol(sleeve,card),'thread_engagement_mm':1.2,'notch_seat_contact_half_annulus_mm2':val(math.pi/2*(2**2-1.75**2))})
# Real PCB read-back XY envelopes; manufacturer-size component envelopes,
# not an exact model of unselected buck placeholders.
height={'U1':1.0,'L1':2.0,'U2':1,'R1':1,'U11':1,'U12':1,'U13':1,'U14':1,'U3':1.0,'J11':2.65,'C31':1.8,'C32':1.8,'C33':.55,'R31':.4,'R32':.4,'R33':.4,'R34':.4,'R35':.4,'R36':.4,'TP1':.02,'TP2':.02,'TP3':.02,'TP4':.02,'TP32':.02,'TP33':.02,'TP34':.02}
# Conservative manufacturer envelope or nominal passive body maximum, not a vendor STEP.
for ref,c in G['components'].items():
 if ref in height or ref.startswith('J'):continue
 fp=c['footprint']
 if fp=='MLCC_1206_nominal':height[ref]=2.0
 elif fp=='MLCC_0805_VREG16V':height[ref]=1.4
 elif fp=='MLCC_0402_nominal':height[ref]=.65
 elif fp=='Passive_0402_nominal':height[ref]=.50
 else:raise ValueError((ref,fp))
components=[];service_checks=[]
for i,z in enumerate((32,38,44)):
    for key,h in height.items():
        c=G['components'][key];x0,y0,x1,y1=c['bbox'];F=c['side']=='F'
        s=B(x0,y0,x1,y1,z+1.0 if F else z-h,h)
        assert all(vol(s,q)==0 for q in vcs+bridges)
        assert s.BoundingBox().zmax<=z+4+1e-6,(key,s.BoundingBox().zmax,z)
        components.append((i,key,s))
    for j,x in enumerate((-36.75,-12.25,12.25,36.75)):
        # Upper housing nominal vendor dimensions; mating socket/SSD overlap intended.
        s=B(x-11.05,-27.45-6.05,x+11.05,-27.45+3.05,z+1.0,2.3)
        components.append((i,f'M2_socket_{j+1}',s))
    # One alternate DS each layer; other two on the physical PCB are bare locations.
    ref=('J10','J12','J13')[i];x,y=G['components'][ref]['center']
    s=B(x-13.3,y-1.6,x+13.3,y+1.6,z+1.0,1.45)
    components.append((i,ref+'_selected_DS',s))
    for alt in ('J10','J12','J13'):
        if alt==ref:continue
        cx,cy=G['components'][alt]['center']
        for row in (-1.54,1.54):
            # Actual copper pad row rendered as a thin nominal visual strip.
            q=B(cx-11.9,cy+row-.35,cx+11.9,cy+row+.35,z+1.0,.02)
            components.append((i,alt+'_unpopulated_pad_row',q))
# Three front FPCs with matched X positions; host plug 120P, carrier 120P.
t=.15;rad=1.5;W=18.;yc=-61.35;ybend=-59.85
def bend_y(x,zc,top):
    # exact annular arc in YZ, neutral radius 1.5, extending across X.
    def v(r,a):return V(x-W/2,ybend-r*math.cos(a),zc+r*math.sin(a))
    a,b=(0,math.pi/2) if top else (-math.pi/2,0)
    m=(a+b)/2;ri,ro=rad-t/2,rad+t/2
    edges=[cq.Edge.makeThreePointArc(v(ro,a),v(ro,m),v(ro,b)),cq.Edge.makeLine(v(ro,b),v(ri,b)),cq.Edge.makeThreePointArc(v(ri,b),v(ri,m),v(ri,a)),cq.Edge.makeLine(v(ri,a),v(ro,a))]
    return cq.Solid.extrudeLinear(cq.Wire.assembleEdges(edges),[],V(W,0,0))
def taper(x,y0,y1,w0,w1,z):
    # constant thickness planar trapezoid, not an electrical route.
    points=[V(x-w0/2,y0,z),V(x+w0/2,y0,z),V(x+w1/2,y1,z),V(x-w1/2,y1,z)]
    wire=cq.Wire.makePolygon(points+[points[0]])
    return cq.Solid.extrudeLinear(wire,[],V(0,0,t))
fpcs=[];fpc_check=[]
zL=25.1+1.5+t/2
host_solids=[]
for i,(z,x,ref) in enumerate(zip((32,38,44),(-cfg['shared_mainboard']['storage_data_btb_center_pitch_mm'],0,cfg['shared_mainboard']['storage_data_btb_center_pitch_mm']),('J1','J8','J2'))):
    assert next(q for q in host['components'] if q['ref']==ref)['x']==x and next(q for q in host['components'] if q['ref']==ref)['y']==-55
    zH=z+1.0+1.5+t/2
    high=B(x-13,-57.3,x+13,-53.7,zH-t/2,t)
    highstiff=B(x-13,-57.3,x+13,-53.7,zH+t/2,.50)
    highneck=taper(x,ybend,-57.3,W,26,zH-t/2)
    topbend=bend_y(x,zH-rad,True)
    col=B(x-W/2,yc-t/2,x+W/2,yc+t/2,zL+rad,zH-zL-2*rad)
    botbend=bend_y(x,zL+rad,False)
    lowneck=taper(x,ybend,-56.8,W,26,zL-t/2)
    end=B(x-13,-56.8,x+13,-53.2,zL-t/2,t)
    lowstiff=B(x-13,-56.8,x+13,-53.2,zL+t/2,.50)
    parts=[high,highstiff,highneck,topbend,col,botbend,lowneck,end,lowstiff]
    route=cq.Compound.makeCompound(parts)
    fpcs.append(route)
    a=B(x-13.3,-56.69,x+13.3,-53.31,25.1,1.45);host_solids.append((ref,a))
    # Nominal collision check of the routed envelope; mate interfaces touch the
    # DS/DP pairs intentionally. Existing host components are screened in the front zone.
    hostcoll=[]
    for q in host['components']:
        if q['side']!='F' or q['ref'] in ('J1','J2','J8') or not q['h']:continue
        if q['y']-q['d']/2>-43 or abs(q['x']-x)>q['w']/2+13:continue
        s=B(q['x']-q['w']/2,q['y']-q['d']/2,q['x']+q['w']/2,q['y']+q['d']/2,25.1,q['h'])
        k=vol(route,s)
        if k:hostcoll.append([q['ref'],k])
    comps=[]
    for k,ref2,s in components:
        if 'selected_DS' in ref2 or 'unpopulated_pad' in ref2:continue
        if not ref2.startswith('M2_socket'):
            q=vol(route,s)
            if q:comps.append([ref2,q])
    out={'layer':i+1,'host_ref':ref,'disk_ref':('J10','J12','J13')[i],'column_y_mm':yc,'flex_neck_width_mm':W,'flex_end_width_mm':26,'stiffener_thickness_mm':.5,'bend_radius_mm':rad,'R_over_T':rad/t,'nominal_length_centerline_mm':val((zH-zL-2*rad)+math.pi*rad+3.2+4.4),
          'board_overlap_mm3':[vol(route,q) for q in boards],'VC_overlap_mm3':[vol(route,q) for q in vcs],
          'bridge_overlap_mm3':[vol(route,q) for q in bridges],'shell_overlap_mm3':vol(route,shell),'shell_gap_mm':dist(route,shell),'host_component_overlap_mm3':hostcoll,'carrier_component_overlap_mm3':comps}
    assert not any(out['board_overlap_mm3']+out['VC_overlap_mm3']+out['bridge_overlap_mm3']+[out['shell_overlap_mm3']]) and not hostcoll and not comps,out
    fpc_check.append(out)
pair=[vol(fpcs[i],fpcs[j]) for i,j in ((0,1),(0,2),(1,2))]
assert pair==[0,0,0]
# Export name-coded complete local assembly. Shell is a true P7 cut-open section.
asm=cq.Assembly(name='SM128 BTB30 122 VC three independent stepped bridges three-layer carrier local stack')
asm.add(open_shell,name='P7_open_section',color=cq.Color(.67,.72,.76,.35))
asm.add(p7[1],name='P7_mainboard_substrate',color=cq.Color(.12,.32,.21))
for i,q in enumerate(boards):asm.add(q,name=f'carrier_{i+1}',color=cq.Color(.10,.39,.25))
for i,q in enumerate(vcs):asm.add(q,name=f'VC_nominal_{i+1}',color=cq.Color(.70,.53,.30,.45))
for i,q in enumerate(spacers):asm.add(q,name=f'carrier_insulator_{i+1}',color=cq.Color(.90,.84,.67))
for i,q in enumerate(bridges):asm.add(q,name=f'copper_independent_bridge_{i+1}',color=cq.Color(.80,.37,.12))
for i,j,card,bot,top,sleeve,screw in slots:
    n=f'L{i+1}_SSD{j+1}'
    for q,k,c in [(card,'module_PCB',(.09,.22,.30)),(bot,'bottom_component_envelope',(.15,.17,.19)),(top,'top_component_envelope',(.14,.16,.18)),(sleeve,'M2_sleeve',(.7,.58,.3)),(screw,'M2_screw_envelope',(.55,.57,.62))]:
        asm.add(q,name=n+'_'+k,color=cq.Color(*c))
for i,ref,q in components:
    c=(.84,.64,.22) if 'pad' in ref else (.16,.18,.20)
    asm.add(q,name=f'L{i+1}_'+ref+str(len(asm.objects)),color=cq.Color(*c))
for ref,q in host_solids:asm.add(q,name='host_'+ref,color=cq.Color(.16,.18,.20))
for i,q in enumerate(fpcs):asm.add(q,name=f'data_FPC_{i+1}',color=cq.Color(*[(.88,.61,.11),(.18,.52,.89),(.80,.22,.31)][i]))
target=H/'BTB30-122-VC-three-bridge-stack.step';asm.save(str(target))
reopened=cq.importers.importStep(str(target)).solids().vals()
assert len(reopened)>60 and all(q.isValid() for q in reopened)
area=ring.Volume()/18
out={'status':'nominal_mechanical_model_not_qualified','carrier_z_mm':[32.2,38.2,44.2],'carrier_insulation_thickness_mm':.2,'SSD_card_bottom_z_mm':[33.4,39.4,45.4],'nominal_SSD_upper_clearance_mm':.3,'plate_z_spans_mm':[[30,32],[36,38],[42,44]],
     'bridge_z_span_mm':[30,48],'three_bridge_mean_total_section_area_mm2':val(area),'thin_spine_section_area_mm2':val(sum(q.Volume()/18 for q in spines)),'bay_wing_section_area_mm2':val(sum(q[0].Volume()/4 for q in wings)),'three_bridge_mass_kg_if_solid_copper':val(ring.Volume()*8.96e-6),'bridge_to_all_PCB_gap_mm':[[dist(q,b) for b in boards] for q in bridges],
     'bridge_to_shell_gap_mm':[dist(q,shell) for q in bridges],'VC_copper_common_solid_area_mm2':contacts,'three_bridge_pairwise_gap_mm':[dist(bridges[i],bridges[j]) for i,j in ((0,1),(0,2),(1,2))],'per_bridge_section_area_mm2':[val(q.Volume()/18) for q in spines],'per_bridge_bay_area_mm2':[val(q[0].Volume()/4) for q in wings],'per_bridge_mass_kg':[val(q.Volume()*8.96e-6) for q in bridges],'VC_front_pass_slots_required':False,'VC_backside_component_recesses_required':False,'VC_factory_solid_tail_surface_mount_required':True,'VC_interfaces_no_overlap':True,
     'three_bridge_ideal_series_vertical_conductance_W_per_K':val(390/(1000*3*(2/sum(q.Volume()/18 for q in spines)+4/sum(q[0].Volume()/4 for q in wings)))),
     'drive_checks':drivecheck,'sleeve_checks':sleevecheck,'FPC_nominal_checks':fpc_check,'FPC_pairwise_overlap_mm3':pair,
     'full_SSD_four_mm_vendor_fit_qualified':False,'VC_supplier_contact_construction_qualified':False,'flex_signal_impedance_stack_and_assembly_qualified':False,
     'power_stage_envelope_heights_mm':height,'min_service_top_gap_mm': min(4.0-1.0-h for h in height.values()),'STEP_reopened_valid_solids_count':len(reopened)}
print(json.dumps(out,indent=2))
