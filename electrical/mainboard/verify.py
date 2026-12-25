"""A34 real unrouted component placement validation; no electrical-route assertions."""
from pathlib import Path
import argparse,collections as C,hashlib,itertools,json,math,sys,pcbnew as p
from verify_a29_rebuild import fp
from verify_master_a27 import edge
from verify_placement_a33 import blocks
from place import FIXED,xy
H=Path(__file__).resolve().parent
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def uuid(o):return o.m_Uuid.AsString()
def position(f):return tuple(p.ToMM(x)-75 for x in (f.GetPosition().x,f.GetPosition().y))
def nets(f):return {uuid(a):(a.GetNumber(),a.GetNetname()) for a in f.Pads()}
def models(f):return [(m.m_Filename,(m.m_Offset.x,m.m_Offset.y,m.m_Offset.z),(m.m_Scale.x,m.m_Scale.y,m.m_Scale.z),(m.m_Rotation.x,m.m_Rotation.y,m.m_Rotation.z),m.m_Show,m.m_Opacity) for m in f.Models()]
def bounds(f,a):
    x,y,w,d=(a[k] for k in ('x','y','w','d'));body=(x-w/2,y-d/2,x+w/2,y+d/2)
    q=f.GetCourtyard(p.F_CrtYd if a['side']=='F' else p.B_CrtYd)
    if not q.OutlineCount():return body
    box=q.BBox();b=tuple(p.ToMM(v)-75 for v in (box.GetLeft(),box.GetTop(),box.GetRight(),box.GetBottom()))
    return min(body[0],b[0]),min(body[1],b[1]),max(body[2],b[2]),max(body[3],b[3])
def gap(a,b):return max(b[0]-a[2],a[0]-b[2],b[1]-a[3],a[1]-b[3])
def body(a):return (a['x']-a['w']/2,a['y']-a['d']/2,a['x']+a['w']/2,a['y']+a['d']/2)
def verify(old=None,board_path=None,drc=None):
    source=H/'A34-native-placement-template.kicad_pcb'
    board_path=Path(board_path or H/'SM128-mainboard.kicad_pcb')
    a=p.LoadBoard(str(source));b=p.LoadBoard(str(board_path))
    assert not list(a.GetTracks()) and not list(a.Zones())
    assert not list(b.GetTracks()) and not list(b.Zones())
    if old:
        pre=p.LoadBoard(str(old));x,y=blocks(old),blocks(source)
        assert set(x)-set(y)=={'segment','via','zone'}
        for k in y:assert x[k]==y[k],k
        assert sum(x['segment'].values())==1560 and sum(x['via'].values())==363 and sum(x['zone'].values())==33
        assert len(list(pre.GetTracks()))==1923 and len(list(pre.Zones()))==33
    af={f.GetReference():f for f in a.GetFootprints()};bf={f.GetReference():f for f in b.GetFootprints()}
    meta=json.loads((H/'placement.json').read_text());original=json.loads((H/'a34-template-placement.json').read_text())
    rows={r['ref']:r for r in json.loads((H/'a34-layout-positions.json').read_text())};before={r['ref']:r for r in original['components']};current={r['ref']:r for r in meta['components']}
    assert len(af)==len(bf)==len(current)==592 and af.keys()==bf.keys()==before.keys()==current.keys()
    assert edge(a)==edge(b) and a.GetDesignSettings().GetBoardThickness()==b.GetDesignSettings().GetBoardThickness()
    assert b.GetCopperLayerCount()==a.GetCopperLayerCount()==10
    assert edge(a)==edge(b)
    delta=[]
    for ref,oldf in af.items():
        newf=bf[ref];oldr=before[ref];r=current[ref]
        assert uuid(oldf)==uuid(newf) and nets(oldf)==nets(newf),ref
        assert len(oldf.Pads())==len(newf.Pads()) and models(oldf)==models(newf),ref
        assert all(r[k]==oldr[k] for k in ('ref','value','group','h','pattern','pads')),ref
        assert (newf.GetAttributes(),newf.GetValue(),newf.GetFPID().GetLibNickname(),newf.GetFPID().GetLibItemName())==(oldf.GetAttributes(),oldf.GetValue(),oldf.GetFPID().GetLibNickname(),oldf.GetFPID().GetLibItemName()),ref
        assert all(abs(u-v)<1e-6 for u,v in zip(position(newf),(r['x'],r['y'])))
        assert newf.GetLayerName()==r['side']+'.Cu' and newf.GetOrientationDegrees()%360==r['rot']%360
        if ref in rows:
            q=rows[ref]
            assert (q['old_x'],q['old_y'],q['old_side'],q['old_rot'])==tuple(oldr[k] for k in ('x','y','side','rot')) and tuple(q[k] for k in ('x','y','side','rot','w','d'))==tuple(r[k] for k in ('x','y','side','rot','w','d'))
            expected=p.Cast_to_FOOTPRINT(oldf.Duplicate(False))
            if r['side']!=oldr['side']:expected.Flip(expected.GetPosition(),True)
            expected.SetOrientationDegrees(r['rot']);expected.SetPosition(xy(r['x'],r['y']))
            assert fp(expected)==fp(newf),ref
        else:assert fp(oldf)==fp(newf) and oldr==r,ref
        if any(r[k]!=oldr[k] for k in ('x','y','side','rot')):
            assert ref not in FIXED
            delta.append(dict(ref=ref,old_x=oldr['x'],old_y=oldr['y'],new_x=r['x'],new_y=r['y'],old_side=oldr['side'],new_side=r['side'],old_rot=oldr['rot'],new_rot=r['rot'],group=r['group']))
    assert all(fp(af[r])==fp(bf[r]) for r in FIXED)
    assert sum(f.GetPadCount() for f in bf.values())==5751
    assert sum(q.GetNetCode()>0 for f in bf.values() for q in f.Pads())==519
    oldnames={q.GetNetname() for f in af.values() for q in f.Pads() if q.GetNetCode()}
    newnames={q.GetNetname() for f in bf.values() for q in f.Pads() if q.GetNetCode()}
    assert oldnames==newnames and len(oldnames)==98
    assert len({uuid(f) for f in bf.values()})==592 and len({uuid(q) for f in bf.values() for q in f.Pads()})==5751
    # Physical checks use every actual native courtyard plus conservative package envelope.
    outline=meta['base_outline'];boot=current['U26']
    def inside(x,y):return all((v[0]-u[0])*(y-u[1])-(v[1]-u[1])*(x-u[0])>=-1e-6 for u,v in zip(outline,outline[1:]+outline[:1]))
    for ref,r in current.items():
        if r['h']:
            m=list(bf[ref].Models());assert len(m)==1 and (H/m[0].m_Filename.replace('${KIPRJMOD}/','')).is_file(),ref
        if ref not in ('J3','J4'):
            box=body(r);assert all(inside(x,y) for x,y in itertools.product((box[0],box[2]),(box[1],box[3]))),ref
        if r['side']=='F' and ref!='U26':assert gap(body(boot),body(r))>=1-1e-6,ref
    for s in ('F','B'):
        assert max(r['h'] for r in current.values() if r['side']==s and r['ref'] not in ('J3','J4'))<=(4 if s=='F' else 1.25)
    bbox={r:bounds(bf[r],k) for r,k in current.items()};mb=min((gap(body(r),body(t)),r['ref'],t['ref']) for r,t in itertools.combinations(current.values(),2) if r['side']==t['side'])
    cg=min((gap(bbox[r],bbox[t]),r,t) for r,t in itertools.combinations(bf,2) if current[r]['side']==current[t]['side'])
    changed={r['ref'] for r in delta}
    mcg=min((gap(bbox[r],bbox[t]),r,t) for r,t in itertools.combinations(bf,2) if current[r]['side']==current[t]['side'] and (r in changed or t in changed))
    assert mb[0]>=.18-1e-6 and mcg[0]>=.18-1e-6,(mb,cg,mcg)
    # Old irregular (chamfered) courtyards can have intersecting rectangular bounding boxes.
    # Read their actual native polygons, never waive a real polygon overlap.
    legacy=[]
    for r,t in itertools.combinations(bf,2):
        if current[r]['side']!=current[t]['side'] or gap(bbox[r],bbox[t])>=0:continue
        assert r not in changed and t not in changed,(r,t)
        layer=p.F_CrtYd if current[r]['side']=='F' else p.B_CrtYd
        q=p.SHAPE_POLY_SET(bf[r].GetCourtyard(layer));q.BooleanIntersection(bf[t].GetCourtyard(layer))
        assert q.Area()==0,(r,t)
        legacy.append({'refs':[r,t],'rectangular_bbox_gap_mm':round(gap(bbox[r],bbox[t]),6),'actual_courtyard_polygon_overlap_mm2':0})
    # Confirm two physically aligned rows of converter families, not merely counts.
    for u,l,y,x1,x2 in [('U31','L8',-10.5,-53.45,-57.9),('U60','L60',-20,-53.45,-57.9),('U61','L61',-29.5,-53.45,-57.9),('U33','L9',-21,43,49),('U34','L10',-12,43,49),('U35','L11',-3,43,49),('U63','L63',6,43,49)]:
        assert (current[u]['x'],current[u]['y'],current[l]['x'],current[l]['y'])==(x1,y,x2,y)
    if drc:
        j=json.loads(Path(drc).read_text());assert not j['violations'] and len(j['unconnected_items'])==415
    result={'parent':'be15ea5f6a7123d0a76aa970320e1149fc392731','new_sha256':sha(board_path),'native_template_sha256':sha(source),'source_prior_board_sha256':sha(old) if old else None,'deleted_segments':1560,'deleted_routing_vias':363,'deleted_zones':33,'mainboard_segments_now':0,'mainboard_vias_now':0,'mainboard_zones_now':0,'old_native_noncopper_template_blocks_exact':bool(old),'total_footprints':592,'pad_objects':5751,'all_footprint_and_pad_UUIDs_and_net_assignments_preserved':True,'assigned_pad_objects':519,'distinct_assigned_nets':98,'fixed_mechanical_and_thermal_refs':sorted(FIXED),'fixed_geometry_exact':True,'board_edges_exact':True,'moved_refs':len(delta),'front_to_back':sum(r['old_side']=='F' and r['new_side']=='B' for r in delta),'back_to_front':sum(r['old_side']=='B' and r['new_side']=='F' for r in delta),'rotations_changed':sum(r['old_rot']!=r['new_rot'] for r in delta),'front_footprints':sum(r['side']=='F' for r in current.values()),'back_footprints':sum(r['side']=='B' for r in current.values()),'minimum_same_side_body_gap_mm':round(mb[0],6),'unchanged_irregular_courtyard_bbox_cases_exact_polygon_overlap_zero':legacy,'minimum_moved_courtyard_gap_mm':round(mcg[0],6),'front_nominal_plane_clearance_mm':.9,'back_nominal_plane_clearance_mm':.25,'drc_violations':0 if drc else None,'drc_unconnected_expected':415 if drc else None,'routing_completed':False,'powerup_qualified':False}
    return result,delta
if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__);arg.add_argument('--old');arg.add_argument('--board');arg.add_argument('--drc');arg.add_argument('--delta')
    ns=arg.parse_args();result,delta=verify(ns.old,ns.board,ns.drc)
    if ns.delta:
        import csv
        with open(ns.delta,'w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(delta[0]),lineterminator='\n');w.writeheader();w.writerows(sorted(delta,key=lambda r:(r['group'],r['ref'])))
    print(json.dumps(result,indent=2))
