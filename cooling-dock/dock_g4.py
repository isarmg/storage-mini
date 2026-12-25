"""Actual Mac Studio G4 200mm enclosure at existing 100mm height; no pressure circuit or fan rotor claims."""
from pathlib import Path
import argparse,json,math,hashlib,itertools
import numpy as np
from scipy.interpolate import BSpline
import cadquery as cq
from OCP.Geom import Geom_BSplineCurve
from OCP.gp import gp_Pnt
from OCP.TColgp import TColgp_Array1OfPnt
from OCP.TColStd import TColStd_Array1OfReal,TColStd_Array1OfInteger
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
from dock_full_face import box,cyl,bounds,overlap,export
H=Path(__file__).resolve().parent
PROFILE=H.parent/'mac-enclosure-profiles/releases/v2.0.0-beta.2/data/profile-definitions/mac-studio-g4.json'
ORIGINAL_STEP=H.parent/'mac-enclosure-profiles/releases/v2.0.0-beta.2/mac-studio/g4/solid-1mm/mac-studio-g4-solid-1mm.stp'
SCALE=200/197
PROFILES=json.loads(PROFILE.read_text())['profiles']

def segments(wall=0):
    if wall==0:return PROFILES['0mm']['segments']
    # The original exact normal-offset curves share the source parameter and degree-seven knot vector.
    # The ideal normal offset is affine in thickness. Interpolate the source 2/3mm fitted poles at
    # wall/SCALE, not simply scale a 3mm source (which would yield 3.0457mm walls).
    alpha=wall/SCALE-2
    ans=[]
    for a,b in zip(PROFILES['2mm']['segments'],PROFILES['3mm']['segments']):
        assert a['degree']==b['degree'] and a['knots']==b['knots']
        p=np.array(a['poles_mm'])*(1-alpha)+np.array(b['poles_mm'])*alpha
        ans.append(dict(degree=a['degree'],knots=a['knots'],poles_mm=p.tolist()))
    return ans

def wire(wall=0):
    edges=[]
    for s in segments(wall):
        poles=np.asarray(s['poles_mm'])*SCALE+100
        if s['degree']==1:
            e=cq.Edge.makeLine(cq.Vector(*poles[0],0),cq.Vector(*poles[-1],0))
        else:
            n=len(poles); pp=TColgp_Array1OfPnt(1,n)
            for i,(x,y) in enumerate(poles,1):pp.SetValue(i,gp_Pnt(x,y,0.0))
            vals,mults=np.unique(s['knots'],return_counts=True)
            kk=TColStd_Array1OfReal(1,len(vals));mm=TColStd_Array1OfInteger(1,len(vals))
            for i,(k,m) in enumerate(zip(vals,mults),1):kk.SetValue(i,float(k));mm.SetValue(i,int(m))
            curve=Geom_BSplineCurve(pp,kk,mm,int(s['degree']),False)
            e=cq.Edge(BRepBuilderAPI_MakeEdge(curve).Edge())
        edges.append(e)
    w=cq.Wire.assembleEdges(edges)
    assert w.IsClosed() and w.isValid()
    return w

def profile_solid(wall,z,Z):
    return cq.Solid.extrudeLinear(wire(wall),[],cq.Vector(0,0,Z-z)).translate((0,0,z))

def profile_evidence():
    maxerr=0.;mind=1e9;maxd=0.
    for so,si in zip(segments(),segments(3)):
        u=np.linspace(0,1,16385)
        co=BSpline(so['knots'],np.array(so['poles_mm'])*SCALE,so['degree'])
        ci=BSpline(si['knots'],np.array(si['poles_mm'])*SCALE,si['degree'])
        q=co(u);p=ci(u);v=co(u,nu=1);norm=np.linalg.norm(v,axis=1)
        normal=np.column_stack([v[:,1],-v[:,0]])/norm[:,None]
        ds=np.linalg.norm(p-q,axis=1)
        maxerr=max(maxerr,float(np.linalg.norm(p-q-3*normal,axis=1).max()))
        mind=min(mind,float(ds.min()));maxd=max(maxd,float(ds.max()))
    outer=profile_solid(0,0,1);inner=profile_solid(3,0,1)
    source=cq.importers.importStep(str(ORIGINAL_STEP)).solids().vals()[0]
    assert abs(outer.Volume()-source.Volume()*SCALE*SCALE)<.002
    assert maxerr<1e-4
    assert abs(inner.BoundingBox().xlen-194)<1e-6
    return dict(source_profile_sha256=hashlib.sha256(PROFILE.read_bytes()).hexdigest(),source_STEP_sha256=hashlib.sha256(ORIGINAL_STEP.read_bytes()).hexdigest(),scale=SCALE,outer_bounds=bounds(outer),inner_bounds=bounds(inner),outer_area_mm2=outer.Volume(),source_scaled_area_mm2=source.Volume()*SCALE*SCALE,inner_area_mm2=inner.Volume(),normal_wall_min_mm=mind,normal_wall_max_mm=maxd,normal_offset_max_vector_error_mm=maxerr,source_outer_edges=12,source_curve_degree=7)

def shell_parts():
    # 3-mm floor and shell; total Z=100mm, feet 15mm. Flat top contact witness matches existing model.
    shell=profile_solid(0,15,97).cut(profile_solid(3,18,98))
    # Openings cut through the true curved wall; use conservative tangential X depth at rounded shoulders.
    outlet=[(15,48,42),(48,70,36),(75,185,34)]
    cutters=[box(180,y,z,201,Y,95) for y,Y,z in outlet]
    # Service cuts; C14 shifted inward/along Y while connector panel/bracket remains open engineering gate.
    ports=[box(192,18,21,201,46,39),box(196,48,26.2,201,58,30.8),cyl(3,6,196,62,30,(1,0,0)),cyl(3,6,196,69,30,(1,0,0))]
    floor_psu=box(9,80,14,130,108,19)
    floor_cold=box(110,114,14,188,183,19).fuse(box(135,75,14,188,114,19))
    pan_hole=box(12,108,14,108,183,19)
    # Apertures lie fully within true inner profile with nominal edges checked later.
    shell=shell.cut(*cutters,*ports,floor_psu,floor_cold,pan_hole,tol=1e-7).clean()
    contact=box(36.5,36.5,97,163.5,163.5,100)
    lid=profile_solid(0,97,100).cut(contact).clean()
    feet=[cyl(8,15,x,y,0) for x,y in ((42,8.5),(42,191.5),(158,8.5),(158,191.5))]
    return {'CASE_G4':shell,'LIFT_OFF_G4_FRAME':lid,'TOP_SSD_CONTACT':contact,**{f'FOOT_{i+1}':g for i,g in enumerate(feet)}},outlet,cutters,ports,[floor_psu,floor_cold,pan_hole]

def shell_only(out):
    out.mkdir(parents=True,exist_ok=True)
    p,*_=shell_parts()
    n,b=export(p,out/'studio-dock-g4-outer-preview.step','Studio G4 200x200x100 corrected shell preview')
    evidence=profile_evidence()
    (out/'studio-dock-g4-profile-audit.json').write_text(json.dumps({**evidence,'shell_bounds_mm':b,'reopened_solids':n},indent=2)+'\n')
    print(json.dumps(evidence,indent=2))
def model():
    p,outlet,cutters,ports,floorcuts=shell_parts()
    inner=profile_solid(3,14,98)
    def clip(g):
        out=g.intersect(inner).clean()
        assert out.isValid() and out.Volume()>0
        return out
    # The custom shroud and divider plates adapt to actual interior; no vendor enclosure is clipped.
    psu=box(4,31,31.5,131,107.2,69.0)
    sep=clip(box(131,70,18,133,112,97).fuse(box(3,110,18,131,112,97),box(133,72,18,197,74,97)))
    p.update({
        'LOP60048_FLAT_MAX_THICKNESS_ENVELOPE':psu,
        'PSU_DEFLECTOR_ROOF':clip(box(3,31,71,131,108,73)),
        'PSU_DUAL_PLENUM_FLOOR_SEPARATOR':clip(box(3,31,29,131,98,31.5)),
        'PSU_CROSSBOARD_PATH_LEFT':clip(box(3,31,31.5,4,107.2,71)),
        'PSU_CROSSBOARD_PATH_RIGHT':box(131,31,31.5,133,70,71),
        'PSU_AIR_INTAKE_BLOCKOFF_AT_FRONT':clip(box(3,29,18,131,31,31.5)),
        'AIR_CIRCUIT_FIREWALL_NOT_SAFETY_RATING':sep,
        'SERVICE_ISOLATION_ENDWALL_A':box(171,8,18,172.5,48,40),
        'SERVICE_ISOLATION_ENDWALL_B':box(171,48,18,172.5,72,34),
        'FULL_WIDTH_TOP_SHROUD':clip(box(171,8,95,197,194,97)).cut(sep).clean(),
        'SHROUD_LEFT_SEAL':clip(box(171,8,42,197,10,95)),
        'SHROUD_RIGHT_SEAL':clip(box(171,192,34,197,194,95)),
        'OUTLET_PSU_SHOULDER_GUIDE':clip(box(191,10,42,197,15,95)),
        'OUTLET_COND_SHOULDER_GUIDE':clip(box(191,185,34,197,192,95)),
        'AC_C14_SERVICE_VOLUME':box(174,18,21,193,46,39),
        'PD_SERVICE_VOLUME':box(184,48,23.7,197,58,33.5),
        'SWITCH_ENVELOPE_1':cyl(2.95,8,189,62,30,(1,0,0)),
        'SWITCH_ENVELOPE_2':cyl(2.95,8,189,69,30,(1,0,0)),
        'DEEP_LOCAL_PAN_NO_COMPRESSOR_APPROVAL':box(12,108,3,108,183,6),
        'DEEP_PAN_WALL_1':box(12,108,6,13,183,18),
        'DEEP_PAN_WALL_2':box(107,108,6,108,183,18),
        'DEEP_PAN_WALL_3':box(13,108,6,107,109,18),
        'DEEP_PAN_WALL_4':box(13,182,6,107,183,18),
        'QX19_BODY_ONLY_NOT_FULL_COMPRESSOR':cyl(28.35,79.7,73,143,8),
    })
    for i,(y,Y,z) in enumerate(((8,48,42),(48,72,36),(74,194,34))):
        p[f'LOWER_STEP_SHROUD_{i+1}']=clip(box(171,y,z-2,197,Y,z))
    # Preserve uncut real 60×60×38mm envelope for all three fans. Air swept volume is deliberately not a rotor model.
    for i,y in enumerate((8,74,134)):
        p[f'FAN_9GA_FRAME_{i+1}']=box(133,y,34,171,y+60,94).cut(cyl(27.5,38,133,y+30,64,(1,0,0))).clean()
    # Real custom rectangular fins rearranged inward, not a clipped fan or commercial coil.
    # No validated compressor piping: these separated straight tubes are geometry witnesses only.
    fin_pitch=2.45;fin_thick=.28
    tube_coords=((178,54),(185,71),(178,85))
    fin_count={}
    for lane,(lo,hi) in {'PSU':(15,70),'COND':(75,185)}.items():
        n=math.floor((hi-lo-fin_thick)/fin_pitch)+1;fin_count[lane]=n
        for i in range(n):
            y=lo+i*fin_pitch;z=34 if lane=='COND' else (42 if y<48 else 36)
            fin=box(172.5,y,z,191,y+fin_thick,95)
            for x,Z in tube_coords:fin=fin.cut(cyl(2.45,fin_thick+2,x,y-1,Z,(0,1,0)))
            p[f'{lane}_COPPER_FIN_{i+1:02}']=fin
        for i,(x,z) in enumerate(tube_coords,1):
            p[f'{lane}_STRAIGHT_TUBE_VISUAL_{i}']=cyl(2.4,hi-lo,x,lo,z,(0,1,0)).cut(cyl(1.8,hi-lo,x,lo,z,(0,1,0)))
    return p,outlet,cutters,ports,floorcuts,fin_count

def full_audit(p,outlet,cutters,ports,floorcuts,fin_count):
    # Actual boolean checks. Classify all preserved hardware separately from custom case/shrouds.
    check={}
    for (n,a),(m,b) in itertools.combinations(p.items(),2):
        v=overlap(a,b)
        if v>.001:check[f'{n}/{m}']=round(v,6)
    return check

def geometry_audit(p,outlet,cutters,ports,floorcuts):
    inner=profile_solid(3,0,100);outer=profile_solid(0,0,100)
    keepout={}
    for name,g in p.items():
        if name.startswith(('CASE','LIFT_OFF','TOP_SSD_CONTACT','FOOT')):continue
        v=max(0.,g.Volume()-g.intersect(inner).Volume())
        if v>.001:keepout[name]=round(v,6)
    assert not keepout,keepout
    feet=[]
    for name,g in p.items():
        if not name.startswith('FOOT'):continue
        missing=max(0.,g.Volume()-g.intersect(outer).Volume())
        # A 0.01mm slice measures the exact supported contact footprint, excluding any bottom hole.
        bb=bounds(g);probe=box(bb[0]-1,bb[1]-1,15,bb[3]+1,bb[4]+1,15.01).intersect(g.translate((0,0,.01)))
        supported=probe.intersect(p['CASE_G4']).Volume()/.01
        area=probe.Volume()/.01
        assert missing<.001 and abs(supported-area)<.005,(name,missing,supported,area)
        feet.append(dict(name=name,outer_overhang_mm3=round(missing,8),foot_top_area_mm2=round(area,6),actual_shell_supported_area_mm2=round(supported,6)))
    # Solve the source right side X(y) using each actual scaled spline, not a round-corner box.
    from scipy.optimize import brentq
    def right_x(wall,y):
        vals=[]
        for seg in segments(wall):
            c=BSpline(seg['knots'],np.array(seg['poles_mm'])*SCALE+100,seg['degree'])
            y0,y1=c(0)[1],c(1)[1]
            if abs(y0-y1)<1e-12:
                if abs(y-y0)<1e-8:vals.extend([c(0)[0],c(1)[0]])
            elif min(y0,y1)-1e-8<=y<=max(y0,y1)+1e-8:
                if abs(y-y0)<1e-8:t=0
                elif abs(y-y1)<1e-8:t=1
                else:t=brentq(lambda t:float(c(t)[1]-y),0,1)
                vals.append(float(c(t)[0]))
        return max(vals)
    opening=[]
    for (y,Y,z),cut in zip(outlet,cutters):
        yy=np.linspace(y,Y,101)
        min_extra=min(right_x(3,float(t))-180 for t in yy)
        assert min_extra>0.1
        assert overlap(cut,p['CASE_G4'])<.001
        # Rightward projected open area can be measured from the true cut ranges; no fin or grille deduction.
        opening.append(dict(Y=[y,Y],Z=[z,95],projected_gross_mm2=(Y-y)*(95-z),minimum_cut_extent_into_actual_inner_mm=min_extra,margin_past_outer_mm=201-max(right_x(0,float(t)) for t in yy)))
    # AC/USB service X cut depth: true profile sampled throughout each aperture.
    service=[]
    for name,y,Y,x in [('C14',18,46,192),('USB-C',48,58,196),('SW1',59,65,196),('SW2',66,72,196)]:
        yy=np.linspace(y,Y,101)
        v=min(right_x(3,float(t))-x for t in yy)
        assert v>.1,(name,v)
        service.append(dict(name=name,minimum_cut_extent_inside_actual_wall_mm=v))
    for c in floorcuts:
        # Bottom holes must not remove actual outer side wall; their XY footprint within interior.
        assert c.Volume()-c.intersect(inner).Volume()<.001
    fans=[]
    # All three full commercial dimensions, not clipped. Frame hole is an aperture witness only.
    for k,g in p.items():
        if k.startswith('FAN_'):
            z=bounds(g);d=[round(z[i+3]-z[i],7) for i in range(3)]
            assert d==[38,60,60]
            fans.append(dict(name=k,bounds_mm=z,dimensions_mm=d))
    # Old actual stored STEP check: XY footprint overhang vs new interior; feet tested vs outer.
    oldfile=H/'cad/studies/studio-dock-full-face-step-study.stp'
    a=cq.Assembly.importStep(str(oldfile));old_hits={};old_types={}
    for name,o in a.objects.items():
        if o.obj is None or name.startswith(('CASE','LIFT_OFF','TOP_SSD_CONTACT')):continue
        q=o.obj.moved(o.loc);allowed=outer if name.startswith('FOOT') else inner
        missing=max(0.,q.Volume()-q.intersect(allowed).Volume())
        if missing>.001:
            old_hits[name]=round(missing,6)
            key='fins' if 'COPPER_FIN' in name else 'tubes' if 'TUBE_VISUAL' in name else 'fans' if name.startswith('FAN_') else 'feet' if name.startswith('FOOT') else 'other'
            old_types[key]=old_types.get(key,0)+1
    return dict(new_internal_XY_except_case_feet_overhang_mm3=keepout,feet_full_support=feet,actual_curve_opening_depth_checks=opening,service_full_throughwall_checks=service,all_bottom_holes_within_inner_profile=True,full_fan_envelopes=fans,original_square_STEP_sha256=hashlib.sha256(oldfile.read_bytes()).hexdigest(),original_components_outside_new_G4_inner_or_outer_mm3=old_hits,original_count_by_type=old_types,original_outside_component_count=len(old_hits))

def run_full(out):
    out.mkdir(parents=True,exist_ok=True)
    p,outlet,cutters,ports,floorcuts,fin_count=model()
    checks=full_audit(p,outlet,cutters,ports,floorcuts,fin_count)
    print('actual intersections',json.dumps(checks,indent=2),flush=True)
    assert not checks,checks
    fit=geometry_audit(p,outlet,cutters,ports,floorcuts)
    n,b=export(p,out/'studio-dock-g4-200x200x100-study.step','Studio G4 200x200x100 revised packaging study')
    evidence=profile_evidence()
    (out/'studio-dock-g4-audit.json').write_text(json.dumps({**evidence,'dimensions_mm':b,'reopened_solids':n,'pairwise_collision_mm3':checks,'fin_counts':fin_count,'fit':fit,'placement_only':True,'pressure_circuit_qualified':False,'fabrication_qualified':False},indent=2)+'\n')
    return checks

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True);parser.add_argument('--shell-only',action='store_true');args=parser.parse_args()
    if args.shell_only:shell_only(args.out)
    else:run_full(args.out)
