"""Independently verify exact imported STEP, service path and open aperture / isolation geometry."""
from pathlib import Path
import hashlib,json,argparse,itertools
import cadquery as cq
from dock_g4 import box,cyl,bounds,overlap,profile_solid
def run(path):
    a=cq.Assembly.importStep(str(path))
    p={n:o.obj.moved(o.loc) for n,o in a.objects.items() if o.obj is not None}
    assert all(s.isValid() for g in p.values() for s in g.Solids())
    assert len([s for g in p.values() for s in g.Solids()])==112
    all_bounds=bounds(cq.Compound.makeCompound(list(p.values())))
    assert max(abs(x-y) for x,y in zip(all_bounds,[0,0,0,200,200,100]))<1e-5
    hits={}
    for (n,x),(m,y) in itertools.combinations(p.items(),2):
        q=overlap(x,y)
        if q>.001:hits[n+'/'+m]=round(q,6)
    assert not hits,hits
    # Clear axial line of approach from open connector-head envelopes, not a full mated commercial plug.
    probes={'C14':box(193,18,21,201,46,39),'USB-C':box(197,48,26.2,201,58,30.8),
            'button_1':cyl(2.95,4,197,62,30,(1,0,0)),'button_2':cyl(2.95,4,197,69,30,(1,0,0))}
    reach={}
    for n,q in probes.items():
        h={k:round(overlap(v,q),8) for k,v in p.items() if overlap(v,q)>.001}
        assert not h,(n,h)
        reach[n]={'clear_axis_witness_volume_mm3':q.Volume(),'solid_obstructions_mm3':h}
    barriers=p['AIR_CIRCUIT_FIREWALL_NOT_SAFETY_RATING']
    assert len(barriers.Solids())==1
    bb=bounds(barriers);assert abs(bb[2]-18)<1e-5 and abs(bb[5]-97)<1e-5
    # Check actual dimensions against old unsliced device envelopes, not fan swept volume.
    fans=[p[f'FAN_9GA_FRAME_{i}'] for i in range(1,4)]
    d=[[round(bounds(v)[i+3]-bounds(v)[i],6) for i in range(3)] for v in fans]
    assert d==[[38,60,60]]*3
    sb=bounds(p['LOP60048_FLAT_MAX_THICKNESS_ENVELOPE']);sd=[round(sb[i+3]-sb[i],6) for i in range(3)]
    assert sd==[127,76.2,37.5]
    cb=bounds(p['QX19_BODY_ONLY_NOT_FULL_COMPRESSOR']);cd=[round(cb[i+3]-cb[i],6) for i in range(3)]
    assert cd==[56.7,56.7,79.7]
    # actual floor cut gross projected XY area from exact through-floor extrusions.
    floor_base=profile_solid(0,15,18);floor_read=p['CASE_G4'].intersect(floor_base)
    outlets={'PSU':box(9,80,15,130,108,18),'cold':box(110,114,15,188,183,18).fuse(box(135,75,15,188,114,18)),'pan':box(12,108,15,108,183,18)}
    gross={}
    for n,v in outlets.items():
        assert overlap(v,floor_read)<.001
        gross[n]=round(v.Volume()/3,6)
    return dict(step_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),step_reopen_pairwise_collision_mm3=hits,readback_bounds_mm=all_bounds,readback_solids=112,clear_service_approach=reach,service_full_mated_plug_qualified=False,continuous_firewall_solids=1,firewall_Z_mm=[18,97],actual_seal_or_mains_safety_qualified=False,actual_readback_fan_mm=d,actual_readback_PSU_mm=sd,actual_readback_body_only_mm=cd,actual_floor_cut_projected_mm2=gross,airflow_qualified=False,fabrication_qualified=False)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('step',type=Path);a=ap.parse_args();print(json.dumps(run(a.step),indent=2))
