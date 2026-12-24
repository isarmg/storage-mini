"""A26 actual existing stack + host power connector bodies and three *partial*
front power-flex vertical corridors. End transitions to crimp J11 are NOT modelled.
No change to A25 STEP, VC, bridge, SSD, data flex or enclosure geometry.
"""
from pathlib import Path
import json,math
import cadquery as cq
H=Path(__file__).resolve().parent
# Reuse all A25 exact native geometry checks, stop before that script saves A25 artifacts.
source=(H/'verify_a25_stack.py').read_text().split('# Export name-coded complete local assembly.')[0]
ns={'__file__':str(H/'verify_a25_stack.py'),'__name__':'_a25_geometry_reuse'};exec(compile(source,str(H/'verify_a25_stack.py'),'exec'),ns)
B=ns['B'];vol=ns['vol'];dist=ns['dist'];bounds=ns['bounds'];shell=ns['shell'];vcs=ns['vcs'];bridges=ns['bridges'];boards=ns['boards'];fpcs=ns['fpcs'];host=ns['host'];p7=ns['p7'];data=ns['fpc_check']
parts=[];out=[]
# Real annular, 1.5mm neutral-radius bend envelopes; these stop before the
# unwired horizontal end transition and do not depict a finished cable.
def bend(cx,zc,top):
    w=4.;t=.2;r=1.5;V=cq.Vector;yb=-59.85
    def v(rr,angle):return V(cx-w/2,yb-rr*math.cos(angle),zc+rr*math.sin(angle))
    a,b=(0,math.pi/2) if top else (-math.pi/2,0);m=(a+b)/2;ri,ro=r-t/2,r+t/2
    ee=[cq.Edge.makeThreePointArc(v(ro,a),v(ro,m),v(ro,b)),cq.Edge.makeLine(v(ro,b),v(ri,b)),cq.Edge.makeThreePointArc(v(ri,b),v(ri,m),v(ri,a)),cq.Edge.makeLine(v(ri,a),v(ro,a))]
    return cq.Solid.extrudeLinear(cq.Wire.assembleEdges(ee),[],V(w,0,0))
for i,(cx,zend) in enumerate([(14,33.0),(-16.5,39.0),(-11.5,45.0)],1):
    # 0.2mm outer insulation envelope, 4mm width, separate 1.65mm copper
    # conductors. Only straight central segment; no hidden end transition.
    vertical=B(cx-2,-61.45,cx+2,-61.25,28.0,zend-28)
    q=cq.Compound.makeCompound([vertical,bend(cx,28,False),bend(cx,zend,True)])
    parts.append(q)
    item={'layer':i,'vertical_envelope_mm':bounds(vertical),'partial_route_with_two_bends_mm':bounds(q),'bend_neutral_radius_mm':1.5,'R_over_total_FPC_t':7.5,'copper_candidate_width_each_mm':1.65,'copper_each_mm':.07,'minimum_shell_gap_mm':dist(q,shell),'VC_gap_mm':[dist(q,t) for t in vcs],'VC_overlap_mm3':[vol(q,t) for t in vcs],'bridge_overlap_mm3':[vol(q,t) for t in bridges],'PCB_overlap_mm3':[vol(q,t) for t in boards],'data_FPC_overlap_mm3':[vol(q,t) for t in fpcs],'data_FPC_gap_mm':[dist(q,t) for t in fpcs],'shell_overlap_mm3':vol(q,shell)}
    assert not any(item['VC_overlap_mm3']+item['bridge_overlap_mm3']+item['PCB_overlap_mm3']+item['data_FPC_overlap_mm3']+[item['shell_overlap_mm3']]),item
    out.append(item)
assert not any(vol(a,b) for i,a in enumerate(parts) for b in parts[i+1:])
# Read actual host placement dimensions and model envelope, not new CAD proxies for
# connector mating or wire insertion. PCB is exact P7 substrate.
components=[];fit=[]
for ref in ('J5','J6','J9','U27','U28','U56'):
    a=next(x for x in host['components'] if x['ref']==ref);x,y,w,d,h=a['x'],a['y'],a['w'],a['d'],a['h'];z=25.1
    q=B(x-w/2,y-d/2,x+w/2,y+d/2,z,h);components.append((ref,q))
    f={'ref':ref,'center_mm':[x,y,z],'nominal_ABB_mm':bounds(q),'top_clearance_mm':30-(z+h),'shell_overlap_mm3':vol(q,shell),'VC_overlap_mm3':[vol(q,t) for t in vcs],'data_FPC_overlap_mm3':[vol(q,t) for t in fpcs],'power_vertical_overlap_mm3':[vol(q,t) for t in parts]}
    assert not any(f['VC_overlap_mm3']+f['data_FPC_overlap_mm3']+f['power_vertical_overlap_mm3']+[f['shell_overlap_mm3']]),f
    fit.append(f)
A=cq.Assembly(name='A26 front power-strip corridors ONLY; no completed harness')
A.add(ns['open_shell'],name='P7_open_section',color=cq.Color(.75,.79,.83,.22));A.add(p7[1],name='P7_mainboard_substrate',color=cq.Color(.1,.35,.23))
for i,q in enumerate(vcs,1):A.add(q,name=f'VC_nominal_{i}',color=cq.Color(.77,.55,.26,.3))
for i,q in enumerate(bridges,1):A.add(q,name=f'copper_independent_bridge_{i}',color=cq.Color(.82,.3,.1))
for i,q in enumerate(boards,1):A.add(q,name=f'carrier_{i}',color=cq.Color(.1,.43,.28))
for i,q in enumerate(fpcs,1):A.add(q,name=f'data_FPC_{i}',color=cq.Color(*[(.92,.58,.1),(.16,.52,.91),(.83,.17,.27)][i-1]))
for i,q in enumerate(parts,1):A.add(q,name=f'power_vertical_and_bends_only_{i}',color=cq.Color(.45,.12,.65))
for ref,q in components:A.add(q,name=ref,color=cq.Color(.18,.18,.18))
path=H/'A26-front-power-corridors-partial.step';A.save(str(path));re=cq.importers.importStep(str(path)).solids().vals();assert re and all(q.isValid() for q in re)
res={'status':'partial_vertical_and_bends_only_not_harness_qualified','existing_A25_data_FPC_nominal_checks':data,'power_vertical_segments':out,'host_power_envelopes':fit,'pairwise_power_vertical_overlap_mm3':[vol(parts[i],parts[j]) for i,j in ((0,1),(0,2),(1,2))],'AWG22_1p2_to_1p5mm_round_wire_cannot_pass_0p8_to_1mm_VC_gap':True,'annular_upper_lower_bends_modelled':True,'horizontal_end_transition_connector_mating_and_strain_relief_modelled':False,'flex_vendor_current_and_insulation_qualified':False,'reopened_valid_solids':len(re)}
(H/'a26-host12-power-fit.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res,indent=2))
