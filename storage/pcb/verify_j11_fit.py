"""J11 three-dimensional nominal envelope gate; not cable/thermal qualification.

Reads the electrical geometry from verify_j11 output and the exact mechanical
profile assembly supplied by the current revision. The A6 assembly may lack
complete FPCs; this script never interprets absence as a clearance success.
Run with the CadQuery Python environment; use the actual three-board STEP.
"""
import argparse,hashlib,json
from pathlib import Path
import cadquery as cq

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('assembly',type=Path,help='current real STEP with three board solids and bridge')
args=parser.parse_args()
def load(p): return json.loads(Path(p).read_text())
def r(x):return round(x,6)
geometry=load(ROOT/'mechanical/geometry.json')
system=load(ROOT/'design.json')
electrical=load(HERE/'j11-validation.json')
stack=system['stack_bottom_to_top_mm']
z=system['shell_wall_mm']
boards=[]; limits=[]
for part,h in stack.items():
    if part.endswith('_drive_bay'):
        boards.append(z)
        limits.append(z+h)
    z+=h
assert len(boards)==3 and boards==[32,38,44] and limits==[36,42,48]
assert len(geometry['m2'])==4 and system['outer_mm']==[128,128,50]
def bounds(s):
    b=s.BoundingBox()
    return tuple(r(v) for v in (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax))
def box(b,z,h):
    return cq.Solid.makeBox(b[2]-b[0],b[3]-b[1],h,cq.Vector(b[0],b[1],z))
def clearance(a,b):return {'overlap_mm3':r(a.intersect(b).Volume()),'gap_mm':r(a.distance(b))}
solid=cq.importers.importStep(str(args.assembly)).solids().vals()
assert all(s.isValid() for s in solid)
labels={}
for i,s in enumerate(solid):
    b=bounds(s)
    j=next((k for k,z in enumerate(boards) if abs(b[2]-z)<.001 and abs(b[5]-(z+.8))<.001 and b[3]-b[0]>90 and b[4]-b[1]>110),None)
    labels['carrier_'+str(j+1) if j is not None else 'local_part_'+str(i+1)] = s
assert all('carrier_'+str(i+1) in labels for i in range(3))
other=[(name,s) for name,s in labels.items() if not name.startswith('carrier_')]
bridge=[(name,s) for name,s in other if abs(bounds(s)[0]-37)<.01 and abs(bounds(s)[1]-45)<.01 and abs(bounds(s)[3]-53)<.01 and abs(bounds(s)[4]-54.5)<.01]
assert len(solid)==7 and len(bridge)==1, 'three-layer right copper bridge missing or changed'
p7=cq.importers.importStep(str(ROOT/'mechanical/enclosure/P7/SM128-P7-fit-study.step')).solids().vals()
assert len(p7)==4
historical=cq.importers.importStep(str(ROOT/'mechanical/fpc/A5-local-bridge.step')).solids().vals()
assert len(historical)==9
# The prior two-FPC envelopes establish only a preserved left-front corridor;
# they are not the current three-FPC routing. Use conservative projected gap.
old_fpc=[bounds(s) for s in historical[3:]]
left_fpc_right=max(b[3] for b in old_fpc)
report={'assembly_sha256':hashlib.sha256(args.assembly.read_bytes()).hexdigest(),'current_three_FPC_layout_present':False,'prior_A5_FPC_max_X_mm':left_fpc_right,'J11_header_projected_gap_from_prior_FPC_mm':r(electrical['header_bbox_mm'][0]-left_fpc_right),'J11_mated_projected_gap_from_prior_FPC_mm':r(electrical['mated_bbox_screen_mm'][0]-left_fpc_right),'status':'nominal_geometry_only','board_z_mm':boards,'drive_bay_limit_z_mm':limits,'connector_height_mm':2.65,'next_buck_U1_planar_keepout_begins_x_mm':3.45,'mated_exit_to_U1_gap_mm':r(3.45-electrical['mated_bbox_screen_mm'][2]),
        'mated_housing_height_mm':2.65,'nominal_above_mounting_surface_body_margin_mm':[],
        'local_step_solid_count':len(solid),'local_step_noncarrier_bounds_mm':{name:bounds(s) for name,s in other},
        'harness_installed_and_bend_verified':False,'three_layer_power_flex_or_harness_routing_unresolved':True,'tolerance_shock_thermal_and_assembly_sequence_qualified':False,
        'checks':[]}
# 2.65 conservative: vendor nominal 2.60, simplified model tallest 2.6325.
for layer,(z,top) in enumerate(zip(boards,limits),1):
    base=z+.8
    report['nominal_above_mounting_surface_body_margin_mm'].append(r(top-base-2.65))
    for kind,rect in [('header',electrical['header_bbox_mm']),('mated',electrical['mated_bbox_screen_mm'])]:
        s=box(rect,base,2.65)
        rec={'layer':layer,'kind':kind,'envelope_mm':bounds(s)}
        rec['other_local_parts']={name:clearance(s,q) for name,q in other}
        rec['P7_solids_historical_reference']={str(i):clearance(s,q) for i,q in enumerate(p7)}
        rec['all_three_carriers']={name:clearance(s,q) for name,q in labels.items() if name.startswith('carrier_')}
        rec['four_planar_drive_envelopes']=[clearance(s,box([d['center'][0]-d['size'][0]/2,d['center'][1]-d['size'][1]/2,d['center'][0]+d['size'][0]/2,d['center'][1]+d['size'][1]/2],z,4)) for d in geometry['m2']]
        assert all(v['overlap_mm3']==0 for key in ('other_local_parts','P7_solids_historical_reference','all_three_carriers') for v in rec[key].values()),rec
        assert all(v['overlap_mm3']==0 and v['gap_mm']>=1.30 for v in rec['four_planar_drive_envelopes']),rec
        report['checks'].append(rec)
assert min(report['nominal_above_mounting_surface_body_margin_mm'])>=.5499
print(json.dumps(report,indent=2,sort_keys=True))
