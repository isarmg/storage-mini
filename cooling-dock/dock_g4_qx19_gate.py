"""Visual/quantified manufacturer-drawing body and suction envelope conflict, NOT a full compressor CAD model."""
from pathlib import Path
import argparse,json,hashlib
import cadquery as cq
from dock_g4 import profile_solid,bounds,overlap,cyl,export
from dock_full_face import box
from render_dock_g4 import render,parts

def run(main,out):
    out.mkdir(parents=True,exist_ok=True)
    a=cq.Assembly.importStep(str(main));p={n:o.obj.moved(o.loc) for n,o in a.objects.items() if o.obj is not None}
    source='https://uploads.strikinglycdn.com/files/85a578ab-936f-4547-9c36-33dd290668be/48V%20QX1903VDL%28H%29%20Spec..pdf'
    inner=profile_solid(3,0,110)
    # The manufacturer drawing has a conservative 30mm diameter by 89.7mm tall suction-side envelope,
    # center 58.5 mm away from body; NOT real pure solid or exact pipe dimensions. Use historical datum Z8.
    body=p['QX19_BODY_ONLY_NOT_FULL_COMPRESSOR']
    cases={}
    for name,dx in [('current',0),('shifted_5mm_study_only',5)]:
        acc=cyl(15,89.7,73+dx-58.5,143,8)
        newbody=body.translate((dx,0,0))
        bodies={'QX19_BODY_DRAWING_ENVELOPE':newbody,'QX19_SUCTION_DRAWING_ENVELOPE_NOT_REAL_PIPE':acc}
        hits={f'{n}/{k}':round(overlap(q,v),6) for n,q in bodies.items() for k,v in p.items() if not k.startswith('QX19') and overlap(q,v)>.001}
        miss={n:round(max(0,q.Volume()-q.intersect(inner).Volume()),6) for n,q in bodies.items()}
        cases[name]=dict(suction_bounds_mm=bounds(acc),body_bounds_mm=bounds(newbody),suction_shoulder_above_lid_underside_mm=round(bounds(acc)[5]-97,6),outside_inner_XY_envelope_mm3=miss,actual_case_and_internal_part_intersections_mm3=hits)
        if name=='current':
            witness={k:v for k,v in p.items() if k.startswith(('CASE_G4','LIFT_OFF_G4','TOP_SSD_CONTACT','DEEP','FOOT'))}
            witness.update(bodies)
            path=out/'studio-dock-g4-qx19-suction-fit-gate.step';n,b=export(witness,path,'G4 QX19 manufacturer drawing envelope conflicts ONLY')
            # Actual CAD wedge open and lid removed visually, not geometry modification.
            render(parts(path),145,30,('CASE_G4','TOP_SSD_CONTACT'),3.8,(100,100,50)).save(out/'dock-g4-qx19-conflict.png')
            cases[name]['witness_step_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();cases[name]['witness_reopened_solids']=n
    result=dict(manufacturer_source=source,main_assembly_sha256=hashlib.sha256(main.read_bytes()).hexdigest(),existing_Z_datum_mm=8,compressor_full_fit_qualified=False,drive_and_actual_cap_height_known=False,warning='Suction envelope is conservative manufacturer-drawing bound, not exact physical pipe. Case height remains 100mm.',cases=cases)
    (out/'studio-dock-g4-qx19-fit-gate.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('main',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();run(a.main,a.out)
