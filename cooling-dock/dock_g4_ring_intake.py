"""Mac Studio-inspired actual detachable annular G4 intake floor; mechanical study, not fabrication/CFD."""
from pathlib import Path
import argparse,math,json,hashlib,itertools
import cadquery as cq,numpy as np
from scipy.interpolate import BSpline
from dock_g4 import H,SCALE,segments,wire,profile_solid,shell_parts
from dock_full_face import box,cyl,bounds,overlap,export
PARENT=H/'cad/studies/studio-dock-g4-200x200x100-study.step'
D=5.;PITCH=6.2;INNER_RADIUS=44.;PHASE=0.;RADIAL_SHIFT=0.
FEET=[(42,8.5),(42,191.5),(158,8.5),(158,191.5)]
TABS=[(20,14),(180,14),(24,187.5),(180,184)]
PAN_HOLE=(11.5,107.5,108.5,183.5)
def hole_layout():
    pts=np.concatenate([BSpline(s['knots'],np.array(s['poles_mm'])*SCALE+100,s['degree'])(np.linspace(0,1,1000,endpoint=False)) for s in segments(3)])
    edges=np.roll(pts,-1,axis=0)-pts;length=np.linalg.norm(edges,axis=1);r=D/2
    groups={'PSU':[],'COND':[]}
    for j,R in enumerate(np.arange(INNER_RADIUS+r+1+RADIAL_SHIFT,140,PITCH)):
        n=int(2*math.pi*R/PITCH)
        for k in range(n):
            a=2*math.pi*(k+(j%2)*.5+PHASE)/n;x=100+R*math.cos(a);y=100+R*math.sin(a)
            if any(math.hypot(x-X,y-Y)<rr+r+1 for X,Y,rr in [(x,y,8) for x,y in FEET]+[(x,y,5) for x,y in TABS]):continue
            if any(X-4-r-1<x<X+4+r+1 and (y<Y+r+1 if Y<100 else y>Y-r-1) for X,Y in TABS):continue
            dx=x-pts[:,0];dy=y-pts[:,1];dist=-(edges[:,0]*dy-edges[:,1]*dx)/length
            if dist.min()<r+1.5:continue
            if PAN_HOLE[0]-r-1<x<PAN_HOLE[2]+r+1 and PAN_HOLE[1]-r-1<y<PAN_HOLE[3]+r+1:continue
            if x<131-r-1 and y<110-r-1:group='PSU'
            elif ((x>133+r+1 and y>74+r+1) or y>112+r+1) and not(PAN_HOLE[0]-r-1<x<PAN_HOLE[2]+r+1 and PAN_HOLE[1]-r-1<y<PAN_HOLE[3]+r+1):group='COND'
            else:continue
            groups[group].append([float(x),float(y)])
    return groups
def circle(x,y,r):
    return cq.Wire.makeCircle(r,cq.Vector(x,y,0),cq.Vector(0,0,1))
def rectwire(l,b,r,t):
    return cq.Wire.makePolygon([cq.Vector(x,y,0) for x,y in [(l,b),(r,b),(r,t),(l,t),(l,b)]])
def make_plate(groups):
    holes=[circle(x,y,D/2) for a in groups.values() for x,y in a]+[circle(x,y,1.7) for x,y in TABS]+[rectwire(*PAN_HOLE)]
    q=cq.Solid.extrudeLinear(wire(3),holes,cq.Vector(0,0,3)).translate((0,0,15))
    assert q.isValid() and len(q.Solids())==1
    return q
def model():
    a=cq.Assembly.importStep(str(PARENT));old={n:o.obj.moved(o.loc) for n,o in a.objects.items() if o.obj is not None};p=dict(old);groups=hole_layout()
    _,_,outlets,ports,_=shell_parts()
    shell=profile_solid(0,15,97).cut(profile_solid(3,15,98)).cut(*outlets,*ports,tol=1e-7).clean()
    limit=profile_solid(0,18,22);ribs=[]
    for x,y in TABS:
        rib=box(x-4,0,18,x+4,y,22) if y<100 else box(x-4,y,18,x+4,200,22)
        rib=rib.fuse(cyl(4,4,x,y,18)).intersect(limit).clean().cut(cyl(1.25,4,x,y,18))
        assert rib.isValid() and rib.Volume()>0;ribs.append(rib)
    shell=shell.fuse(*ribs,tol=1e-7).clean();assert shell.isValid() and len(shell.Solids())==1
    p['CASE_G4']=shell;p['DETACHABLE_3MM_PERFORATED_G4_COVER']=make_plate(groups)
    p['PAN_PERIMETER_NOMINAL_GASKET']=box(PAN_HOLE[0],PAN_HOLE[1],15,PAN_HOLE[2],PAN_HOLE[3],18).cut(box(12,108,15,108,183,18))
    p['CENTRAL_SUPPORT_RING_RELIEVED_FOR_DEEP_PAN']=cyl(43,15,100,100,0).cut(cyl(35,15,100,100,0),box(10.5,106.5,-1,109.5,184.5,16)).clean()
    inner=profile_solid(3,18,98)
    p['PSU_DUAL_PLENUM_FLOOR_SEPARATOR']=box(3,3,29,131,98,31.5).intersect(inner).clean()
    del p['PSU_AIR_INTAKE_BLOCKOFF_AT_FRONT']
    p['PSU_UNDERPLENUM_RIGHT_WALL']=box(131,3,18,133,70,31.5).intersect(inner).clean()
    return p,old,groups
def plate_bores(plate,groups):
    # Cylinder faces of the actual B-Rep prove full thickness, center and radius of every bored hole.
    wanted=[(k,x,y,D/2) for k,v in groups.items() for x,y in v]+[('mount',x,y,1.7) for x,y in TABS]
    found=[]
    for f in plate.Faces():
        if f.geomType()!='CYLINDER':continue
        b=bounds(f)
        if abs((b[5]-b[2])-3)<1e-5:found.append(((b[0]+b[3])/2,(b[1]+b[4])/2,(b[3]-b[0])/2))
    for lane,x,y,r in wanted:
        assert any(max(abs(x-X),abs(y-Y),abs(r-R))<1e-5 for X,Y,R in found),(lane,x,y,r)
    assert len(found)==len(wanted),(len(found),len(wanted))
    return len(found)
def audit(p,old,groups):
    changed=(set(p)-set(old))|{'CASE_G4','PSU_DUAL_PLENUM_FLOOR_SEPARATOR'}
    hits={}
    for (n,a),(m,b) in itertools.combinations(p.items(),2):
        if n not in changed and m not in changed:continue
        v=overlap(a,b)
        if v>.001:hits[n+'/'+m]=round(v,6)
    print('intersections:',json.dumps(hits),flush=True);assert not hits,hits
    unchanged=(set(p)&set(old))-{'CASE_G4','PSU_DUAL_PLENUM_FLOOR_SEPARATOR'}
    assert all(bounds(p[n])==bounds(old[n]) and abs(p[n].Volume()-old[n].Volume())<1e-8 for n in unchanged)
    plate=p['DETACHABLE_3MM_PERFORATED_G4_COVER'];assert all(g.isValid() for g in p.values())
    open_area={k:len(v)*math.pi*(D/2)**2 for k,v in groups.items()};total=sum(open_area.values())
    expected=(profile_solid(3,15,18).Volume()-plate.Volume())/3
    pan=(PAN_HOLE[2]-PAN_HOLE[0])*(PAN_HOLE[3]-PAN_HOLE[1]);mount=4*math.pi*1.7**2
    assert abs(expected-total-pan-mount)<1e-4,(expected,total,pan,mount)
    bore_count=plate_bores(plate,groups)
    allholes=[(k,x,y) for k,v in groups.items() for x,y in v]
    minspace=min(math.hypot(x-X,y-Y) for (_,x,y),(_,X,Y) in itertools.combinations(allholes,2))
    assert minspace-D>1.05
    # actual bore center ray/cylinder is clear from tabletop to inside. Plate itself verified by real cylinder face.
    obstacles=['CASE_G4','CENTRAL_SUPPORT_RING_RELIEVED_FOR_DEEP_PAN','PAN_PERIMETER_NOMINAL_GASKET']+[k for k in p if k.startswith('FOOT') or k.startswith('DEEP_')]
    for lane,x,y in allholes:
        probe=cyl(D/2-.02,18.05,x,y,0)
        for k in obstacles:
            v=overlap(probe,p[k]);assert v<.0005,(lane,x,y,k,v)
        if lane=='PSU':assert x+D/2<131 and y+D/2<110
        else:assert (x-D/2>133 and y-D/2>74) or y-D/2>112
    support={}
    for k,g in p.items():
        if not(k.startswith('FOOT') or k.startswith('CENTRAL_SUPPORT')):continue
        bb=bounds(g);probe=g.translate((0,0,.01)).intersect(box(bb[0]-1,bb[1]-1,15,bb[3]+1,bb[4]+1,15.01))
        full=probe.Volume()/.01;touch=(probe.intersect(p['CASE_G4']).Volume()+probe.intersect(plate).Volume())/.01
        assert abs(full-touch)<.005,(k,full,touch)
        support[k]={'nominal_support_contact_mm2':round(touch,6),'full_top_area_mm2':round(full,6)}
    for x,y in TABS:assert overlap(cyl(1.24,7,x,y,15),p['CASE_G4'])<.001
    # Conservative solid plate with only deep-pan clearance was swept downward; actual hole plate cannot collide if this larger body clears.
    conservative=profile_solid(3,15,18).cut(box(PAN_HOLE[0],PAN_HOLE[1],15,PAN_HOLE[2],PAN_HOLE[3],18))
    removal={}
    opts={k:g for k,g in p.items() if k not in ('DETACHABLE_3MM_PERFORATED_G4_COVER','PAN_PERIMETER_NOMINAL_GASKET','CENTRAL_SUPPORT_RING_RELIEVED_FOR_DEEP_PAN') and not k.startswith('FOOT')}
    for dz in (1.,3.,6.,12.,18.):
        moved=conservative.translate((0,0,-dz));h={k:round(overlap(moved,g),6) for k,g in opts.items() if overlap(moved,g)>.001}
        assert not h,(dz,h);removal[str(dz)]=h
    perimeter=wire().Length();gross=perimeter*15;shadow=gross-4*16*15
    plenum=box(3,75,18,131,75.01,29).intersect(profile_solid(3,18,29))
    blocked=sum(overlap(plenum,g) for g in p.values());actual=round((plenum.Volume()-blocked)/.01,6)
    assert actual>1000
    slot=box(3,98.1,29.99,131,109.9,30).intersect(profile_solid(3,29.99,30))
    rear_open=(slot.Volume()-sum(overlap(slot,g) for g in p.values()))/.01;assert rear_open>1000
    return dict(placement_only=True,part_pair_intersections_mm3=hits,all_part_native_valid=True,old_unchanged_component_count=len(unchanged),hole_diameter_mm=D,nominal_pitch_mm=PITCH,central_solid_radius_mm=INNER_RADIUS,perforations={k:len(v) for k,v in groups.items()},open_bore_net_mm2=open_area,total_true_air_open_mm2=total,plate_volume_opening_check_mm2=expected,actual_full_height_cylinder_faces_including_mounts=bore_count,pan_clearance_cut_mm2=pan,mechanical_screw_clearances_not_intake_mm2=mount,minimum_hole_web_mm=minspace-D,holes_axis_unblocked=True,holes_xy=groups,plate_nominal_downward_clearance_test_after_feet_ring_gasket_removed_mm=removal,detachable_plate_mount_axes_4=True,case_integral_bosses_count=4,actual_support_contact=support,actual_desk_gap_under_floor_mm=15,actual_deep_pan_min_desk_gap_mm=3,actual_outer_perimeter_mm=perimeter,peripheral_gross_entry_mm2=gross,conservative_foot_shadow_entry_mm2=shadow,psu_plenum_y75_section_mm2=actual,psu_rear_turn_slot_z30_mm2=rear_open,psu_underplenum_height_mm=11,fail_full_QX19_approval_retained=True,airflow_qualified=False,fabrication_qualified=False)
def run(out):
    out.mkdir(parents=True,exist_ok=True)
    p,old,groups=model();print('holes',{k:len(v) for k,v in groups.items()},flush=True)
    result=audit(p,old,groups);path=out/'studio-dock-g4-ring-intake-study.step';n,bb=export(p,path,'Studio G4 independent annular air intake mechanical packaging')
    result.update(step_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),reopened_solids=n,total_dimensions_mm=bb,source_parent_sha256=hashlib.sha256(PARENT.read_bytes()).hexdigest())
    assert max(abs(x-y) for x,y in zip(bb,[0,0,0,200,200,100]))<1e-5
    (out/'studio-dock-g4-ring-intake-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k!='holes_xy'},flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=Path);a=ap.parse_args();run(a.out)
