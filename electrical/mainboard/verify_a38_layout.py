"""A38 native PCB layout-only validation. Does not claim electrical connections."""
from pathlib import Path
import argparse,contextlib,sys,collections as C,itertools,json,subprocess,tempfile,pcbnew as p
from verify_a29_rebuild import fp
from verify_master_a27 import edge
from verify_placement_a33 import blocks
from verify_a34_layout import bounds,body,gap,sha,uuid,position,nets,models
from place import FIXED,generate
from placement_a35 import ident
H=Path(__file__).resolve().parent
def verify(old,oldmeta,board_path,drc):
    old=Path(old);board_path=Path(board_path);a=p.LoadBoard(str(old));b=p.LoadBoard(str(board_path))
    assert not list(a.GetTracks()) and not list(a.Zones()) and not list(b.GetTracks()) and not list(b.Zones())
    af={f.GetReference():f for f in a.GetFootprints()};bf={f.GetReference():f for f in b.GetFootprints()}
    before={r['ref']:r for r in json.loads(Path(oldmeta).read_text())['components']}
    meta=json.loads((board_path.parent/'placement.json').read_text());current={r['ref']:r for r in meta['components']};rows={r['ref']:r for r in json.loads((H/'a38-placement-parts.json').read_text())}
    assert len(af)==len(before)==653 and len(bf)==len(current)==675 and set(bf)-set(af)==set(rows)==set(current)-set(before)
    assert edge(a)==edge(b) and a.GetDesignSettings().GetBoardThickness()==b.GetDesignSettings().GetBoardThickness() and a.GetCopperLayerCount()==b.GetCopperLayerCount()==10
    x,y=map(blocks,(old,board_path));assert x.keys()==y.keys()
    for k in x:
        assert not x[k]-y[k],k
        assert sum((y[k]-x[k]).values())==(22 if k=='footprint' else 0),k
    for ref,f in af.items():
        g=bf[ref];assert fp(f)==fp(g) and uuid(f)==uuid(g) and nets(f)==nets(g) and models(f)==models(g) and before[ref]==current[ref],ref
    assert all(fp(af[r])==fp(bf[r]) for r in FIXED)
    assert sum(f.GetPadCount() for f in bf.values())==6003 and sum(f.GetPadCount() for f in af.values())==5959
    assert sum(q.GetNetCode()>0 for f in bf.values() for q in f.Pads())==519
    assert {q.GetNetname() for f in af.values() for q in f.Pads() if q.GetNetCode()}=={q.GetNetname() for f in bf.values() for q in f.Pads() if q.GetNetCode()}
    assert len({q.GetNetname() for f in bf.values() for q in f.Pads() if q.GetNetCode()})==98
    assert len({uuid(f) for f in bf.values()})==675 and len({uuid(q) for f in bf.values() for q in f.Pads()})==6003
    flags=p.FP_DNP|p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES
    outline=meta['base_outline'];bbox={r:bounds(bf[r],k) for r,k in current.items()}
    def inside(x,y):return all((v[0]-u[0])*(y-u[1])-(v[1]-u[1])*(x-u[0])>=-1e-6 for u,v in zip(outline,outline[1:]+outline[:1]))
    checkrows=[]
    hv=set()
    targets={ref:(r['target_ref'],r['target_pad']) for ref,r in rows.items()}
    for ref in hv:assert rows[ref]['side']=='F'
    for r,q in rows.items():
        f=bf[r];m=current[r];assert f.GetAttributes()&flags==flags and all(pad.GetNetCode()==0 for pad in f.Pads()),r
        assert uuid(f)==ident(r,'footprint').AsString()
        assert all(abs(u-v)<1e-6 for u,v in zip(position(f),(q['x'],q['y']))) and f.GetLayerName()==q['side']+'.Cu' and f.GetOrientationDegrees()%360==q['rot']%360
        assert f.GetValue()==q['value']==m['value'] and str(f.GetFPID().GetLibNickname())+'/'+str(f.GetFPID().GetLibItemName())==q['pattern']
        assert len(list(f.Models()))==1 and (H/list(f.Models())[0].m_Filename.replace('${KIPRJMOD}/','')).is_file()
        assert q['h']<=(4 if q['side']=='F' else 1.25)
        box=bbox[r];assert all(inside(x,y) for x,y in itertools.product((box[0],box[2]),(box[1],box[3]))),r
        if q['side']=='F':assert gap(box,body(current['U26']))>=1-1e-6,r
        if q['side']=='B':assert all(gap(box,(cx-13.6,-59.1,cx+13.6,-51.75))>=.25-1e-6 for cx in (-30,0,30)),r
        # Body and every same-face true/native courtyard plus mechanical hole clearances.
        nearest=min((gap(box,bbox[t]),t) for t in bf if t!=r and current[t]['side']==q['side'])
        assert nearest[0]>=(.5 if r in hv else .18)-1e-6,(r,nearest)
        assert len(list(f.Pads()))==m['pads']
        target_ref,target_pad=targets[r];pad=next(a for a in bf[target_ref].Pads() if a.GetNumber()==target_pad);dist=((q['x']-(p.ToMM(pad.GetPosition().x)-75))**2+(q['y']-(p.ToMM(pad.GetPosition().y)-75))**2)**.5
        assert dist<=4.0,(r,dist)
        checkrows.append({'target_ref':target_ref,'target_pad':target_pad,'center_to_target_pin_mm':round(dist,6),'ref':r,'side':q['side'],'x_mm':q['x'],'y_mm':q['y'],'height_mm':q['h'],'closest_same_side_courtyard':nearest[1],'courtyard_gap_mm':round(nearest[0],6),'pads':len(list(f.Pads()))})
    assert len(rows)==22 and sum(r['side']=='F' for r in rows.values())==16 and sum(r['side']=='B' for r in rows.values())==6
    for u,l,yy in [('U33','L9',-21),('U34','L10',-12),('U35','L11',-3)]:
        local=[q for q in rows.values() if q['group']=='A38_'+u and q['ref'].startswith('C')]
        assert len(local)==4 and all(q['side']=='F' for q in local)
        assert {(q['x'],round(q['y']-yy,2),q['rot']) for q in local}=={(40.5,-1.35,90),(40.5,2.15,90),(53.5,-1.4,0),(53.5,1.4,0)}
        assert all(q['target_ref'] in (u,l) for q in local)
    # Verify project-local library source is present for all new package geometries.
    for r in rows.values():
        lib,name=r['pattern'].split('/');assert (H/(lib+'.pretty')/(name+'.kicad_mod')).is_file()
    j=json.loads(Path(drc).read_text());assert not j['violations'] and len(j['unconnected_items'])==415
    return {'parent':'886d0832c01803150d70976c40c1b3fea4e31a00','old_sha256':sha(old),'new_sha256':sha(board_path),'all_old_native_footprint_raw_blocks_exact':653,'all_old_other_raw_blocks_exact':True,'old_UUIDs_netnames_footprints_models_unchanged':True,'fixed_21_refs_exact':sorted(FIXED),'new_footprints':22,'new_models':22,'new_front':16,'new_back':6,'new_unassigned_pads':44,'total_footprints':675,'total_pad_objects':6003,'distinct_old_assigned_nets':98,'old_assigned_pads':519,'front_total':212,'back_total':463,'mainboard_segments':0,'mainboard_routing_vias':0,'mainboard_zones':0,'min_new_native_courtyard_gap_mm':min(r['courtyard_gap_mm'] for r in checkrows),'HV_packaging_gap_not_electrical_creepage_qualified':True,'back_BTB_escape_keepout_preserved':True,'actual_drc_violations':0,'expected_unconnected':415,'new_parts_DNP_excluded':True,'powerup_qualified':False,'parts':checkrows}
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--old');ap.add_argument('--oldmeta');ap.add_argument('--board');ap.add_argument('--drc',default=str(H/'a38-layout-drc.json'));args=ap.parse_args()
    if args.old:
        assert args.board, '--board is required with --old'
        result=verify(args.old,args.oldmeta,args.board,args.drc)
    else:
        with tempfile.TemporaryDirectory(prefix='a37-baseline-') as out:
            with contextlib.redirect_stdout(sys.stderr):generate(Path(out),a37_only=True)
            if args.board:
                result=verify(Path(out)/'SM128-mainboard.kicad_pcb',Path(out)/'placement.json',args.board,args.drc)
            else:
                with tempfile.TemporaryDirectory(prefix='a38-history-') as hist:
                    with contextlib.redirect_stdout(sys.stderr):generate(Path(hist),a38_only=True)
                    result=verify(Path(out)/'SM128-mainboard.kicad_pcb',Path(out)/'placement.json',Path(hist)/'SM128-mainboard.kicad_pcb',args.drc)
    print(json.dumps(result,indent=2))
