"""Separate +90-degree upper E1.S engineering assembly; no vendor connector modeled."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import cadquery as cq
from step_io import read

CENTERS=(32.3,0.,-32.3)
PCB_Z=26.8
SLOT_Z=45.6
TOL=1e-4

def box(x0,x1,y0,y1,z0,z1):
    return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,cq.Vector(x0,y0,z0))
def rot(s): return s.rotate((0,0,0),(0,0,1),90)
def vol(a,b):
    aa=a.BoundingBox(); bb=b.BoundingBox()
    if any(min(getattr(aa,k+'max'),getattr(bb,k+'max'))-max(getattr(aa,k+'min'),getattr(bb,k+'min'))<=1e-5 for k in 'xyz'):
        return 0.
    return a.intersect(b,tol=1e-7).Volume()
def only(s):
    q=s.Solids()
    assert len(q)==1 and s.isValid(),(len(q),s.Volume())
    return q[0]

def run(path, audit, out):
    assert sha256(path.read_bytes()).hexdigest()=='8ace5be16fb27d453f946b7a57aea85388e8177a0929ed5866a78d0c0538913c'
    s=read(path)
    assert len(s)==50
    assert abs(s[2].BoundingBox().zmax-PCB_Z)<TOL
    assert all(abs(s[i].BoundingBox().xmax-57.61)<TOL for i in (8,9,10))
    components=json.loads(audit.read_text())['placements']
    # PCB top XY sits at (90,85) in KiCad; rear USB-C opening is +Y on STEP.
    drive=[rot(s[i]) for i in (8,9,10)]
    heads=[rot(s[i]) for i in (14,15,16)]
    stems=[]; sockets=[]; pockets=[]; support=[]; holes=[]
    for cx,h,p in zip(CENTERS,heads,drive):
        stem=box(cx-10,cx+10,-58.8,-55.25,PCB_Z,43.0)
        stems.append(stem)
        # Raised socket cross section modeled separately from a real part.
        # Open the entry where the disk edge seats; no dummy electrical contacts.
        opening=box(cx-12.4,cx+12.4,-54.13,-48.9,44.60,46.60)
        raw=h.fuse(stem,tol=1e-7).clean()
        pocket=box(cx-10.35,cx+10.35,-59.15,-54.9,32.50,42.49).fuse(
            box(cx-12.44,cx+12.44,-59.58,-49.53,42.28,48.77),tol=1e-7).clean()
        pockets.append(pocket)
        socket=only(raw.cut(opening,tol=1e-7).clean())
        assert vol(socket,p)<TOL,(cx,vol(socket,p))
        sockets.append(socket)
        land=box(cx-10,cx+10,-58.8,-55.25,26.79,PCB_Z)
        support.append((land.Volume()-vol(land,s[2]))/.01)
        holes.append(vol(socket,s[0]))
    # New outline concepts: cut escape envelopes out of prototype chamber solids.
    # This is NOT a machining instruction for a sealed production vapor chamber.
    clear=cq.Compound.makeCompound(pockets)
    vc4=only(s[4].cut(*pockets,tol=1e-7).clean())
    vc5=only(s[5].cut(*pockets,tol=1e-7).clean())
    copper=[only(rot(s[i]).cut(*pockets,tol=1e-7).clean()) for i in (6,7)]
    after=[s[0],s[1],s[2],s[3],vc4,vc5,*copper,*drive,*s[11:14],*sockets,*s[17:]]
    assert len(after)==50
    # Populate the latest KiCad candidate envelopes for screening only. Their
    # own upper Z is not approved: 5.0 mm placeholder suffices near the feet.
    pts=[]
    for item in components:
        if item['ref'].startswith('J_UP'):continue
        x=item['x_mm']-90
        y=85-item['y_mm']
        w=item['body_width_mm']; h=item['body_length_mm']
        q=box(x-w/2,x+w/2,y-h/2,y+h/2,PCB_Z,PCB_Z+5)
        q=q.rotate((x,y,PCB_Z),(x,y,PCB_Z+1),item['rotation_deg'])
        pts.append((item['ref'],q))
    KiCad=[[ref for ref,q in pts if vol(socket,q)>TOL] for socket in sockets]
    still=[]
    for i in [4,5,*range(6,11),14,15,16]:
        for j in [0,1,2,*range(4,20)]:
            if i==j or (j in [4,5,*range(6,11),14,15,16] and j<i):continue
            v=vol(after[i],after[j])
            # Legacy lower holders are untouched; no old overlap hidden by omission.
            if v>TOL: still.append([i,j,round(v,6)])
    names={0:'Chassis',1:'SSD flat cover',2:'Host mainboard',3:'Battery insulation copper',
           4:'Lower vapor chamber revised blank',5:'Middle vapor chamber revised blank',
           6:'Copper infill left after 90deg',7:'Copper infill right after 90deg'}
    for i in range(3):
        names[8+i]=f'Upper E1.S {i+1} rotated 90deg'
        names[11+i]=f'Lower E1.S {i+1} unchanged'
        names[14+i]=f'Upper tall direct socket envelope {i+1}'
        names[17+i]=f'Lower socket original envelope {i+1}'
    col={0:(.47,.54,.64),1:(.44,.54,.62),2:(.10,.29,.35),4:(.70,.41,.19),5:(.68,.40,.20)}
    for i in range(8,11):col[i]=(.17,.52,.37)
    for i in range(11,14):col[i]=(.10,.33,.30)
    for i in range(14,17):col[i]=(.20,.40,.76)
    for i in (6,7):col[i]=(.82,.51,.24)
    a=cq.Assembly(name='Storage Mini upper drives +90deg no-flex study')
    for i,p in enumerate(after):
        a.add(p,name=names.get(i,f'Unchanged part {i:02}'),color=cq.Color(*col.get(i,(.23,.30,.34))))
    out.mkdir(parents=True,exist_ok=True)
    stp=out/'storage-mini-upper-90-direct-fit.stp'
    a.export(str(stp),exportType='STEP')
    assert len(read(stp))==50
    # Export trusted geometry tessellation for an independent render, no hand-drawn part outlines.
    meshes=[]
    for i in range(20):
        if i in (1,3):continue
        pos,faces=after[i].tessellate(.12,.2)
        meshes.append(dict(index=i,name=names.get(i,str(i)),vertices=[list(v.toTuple()) for v in pos],
            faces=faces,color=col.get(i,(.21,.28,.35))))
    (out/'view-mesh.json').write_text(json.dumps(meshes))
    print("STEP reopened; geometry ready; starting service motion checks",flush=True)
    insert=[]
    for n,ssd in enumerate(drive):
        for step in (0.,.5,1.,1.5,2.,2.5,3.,4.,5.):
            q=ssd.translate((0,step,0))
            insert.append([n+1,step,round(vol(q,s[0]),6),round(vol(q,sockets[n]),6)])
    # Core lift with three SSDs mated outside the shell; all internal layers
    # that would block one another move together. Upper lid is removed.
    lift=[]
    core=[i for i in range(2,20)]
    for z in (0.,2.,5.,10.,15.,20.,25.,30.):
        hit=[(i,round(vol(after[i].translate((0,0,z)),s[0]),6)) for i in core]
        lift.append([z,[(i,v) for i,v in hit if v>TOL]])
    report=dict(
      source_sha256=sha256(path.read_bytes()).hexdigest(),reopened_solids=50,
      upper_rotation_deg=90,upper_mating_side='negative Y; opposite rear USB-C',
      upper_ssd_centers_x_mm=list(CENTERS),pcb_top_z_mm=PCB_Z,upper_card_axis_z_mm=SLOT_Z,
      height_axis_above_pcb_mm=round(SLOT_Z-PCB_Z,2),drive_axis_unchanged_z=True,
      lower_drives_and_sockets_unchanged=True,mainboard_and_outer_chassis_unchanged=True,
      removed_from_topology=['common upper daughterboard','all three FPCs'],
      foot_uncovered_area_mm2=[round(x,5) for x in support],
      socket_shell_vol_mm3=[round(x,5) for x in holes],
      named_KiCad_placement_envelope_conflicts=KiCad,
      residual_nominal_intersections_mm3=still,
      withdrawal_sample_mm_shell_socket_overlap=insert,
      core_lift_samples_mm_shell_overlap=lift,
      chamber_volume_removed_mm3=[round(s[4].Volume()-vc4.Volume(),4),round(s[5].Volume()-vc5.Volume(),4)],
      copper_to_cover_tested=False,
      geometry_only='High socket housing/land envelope, not supplier CAD. Newly defined vapor-chamber blanks only; not post-machining.',
    )
    (out/'upper-90-direct-fit.json').write_text(json.dumps(report,indent=2)+'\n')
    print({k:v for k,v in report.items() if k not in ('withdrawal_sample_mm_shell_socket_overlap','core_lift_samples_mm_shell_overlap')},flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('step',type=Path)
    ap.add_argument('pcb_audit',type=Path)
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args()
    run(a.step,a.pcb_audit,a.out)
