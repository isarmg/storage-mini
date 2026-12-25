"""A36 native PCB layout-only validation. Does not claim electrical connections."""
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
    meta=json.loads((H/'placement.json').read_text());current={r['ref']:r for r in meta['components']};rows={r['ref']:r for r in json.loads((H/'a36-placement-parts.json').read_text())}
    assert len(af)==len(before)==636 and len(bf)==len(current)==649 and set(bf)-set(af)==set(rows)==set(current)-set(before)
    assert edge(a)==edge(b) and a.GetDesignSettings().GetBoardThickness()==b.GetDesignSettings().GetBoardThickness() and a.GetCopperLayerCount()==b.GetCopperLayerCount()==10
    x,y=map(blocks,(old,board_path));assert x.keys()==y.keys()
    for k in x:
        assert not x[k]-y[k],k
        assert sum((y[k]-x[k]).values())==(13 if k=='footprint' else 0),k
    for ref,f in af.items():
        g=bf[ref];assert fp(f)==fp(g) and uuid(f)==uuid(g) and nets(f)==nets(g) and models(f)==models(g) and before[ref]==current[ref],ref
    assert all(fp(af[r])==fp(bf[r]) for r in FIXED)
    assert sum(f.GetPadCount() for f in bf.values())==5951 and sum(f.GetPadCount() for f in af.values())==5925
    assert sum(q.GetNetCode()>0 for f in bf.values() for q in f.Pads())==519
    assert {q.GetNetname() for f in af.values() for q in f.Pads() if q.GetNetCode()}=={q.GetNetname() for f in bf.values() for q in f.Pads() if q.GetNetCode()}
    assert len({q.GetNetname() for f in bf.values() for q in f.Pads() if q.GetNetCode()})==98
    assert len({uuid(f) for f in bf.values()})==649 and len({uuid(q) for f in bf.values() for q in f.Pads()})==5951
    flags=p.FP_DNP|p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES
    outline=meta['base_outline'];bbox={r:bounds(bf[r],k) for r,k in current.items()}
    def inside(x,y):return all((v[0]-u[0])*(y-u[1])-(v[1]-u[1])*(x-u[0])>=-1e-6 for u,v in zip(outline,outline[1:]+outline[:1]))
    checkrows=[]
    hv={'C850','C852','C854'}
    targets={'C850':('U7','3'),'C851':('U7','10'),'C852':('U7','20'),'C853':('U7','19'),'C854':('J3','A4'),'C855':('U6','32'),'C856':('U6','1'),'C857':('U6','4'),'C858':('U6','25'),'C859':('U6','14'),'R850':('U7','7'),'R851':('U7','6'),'R852':('U7','9')}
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
        assert dist<=6.5,(r,dist)
        checkrows.append({'target_ref':target_ref,'target_pad':target_pad,'center_to_target_pin_mm':round(dist,6),'ref':r,'side':q['side'],'x_mm':q['x'],'y_mm':q['y'],'height_mm':q['h'],'closest_same_side_courtyard':nearest[1],'courtyard_gap_mm':round(nearest[0],6),'pads':len(list(f.Pads()))})
    # Verify project-local library source is present for all new package geometries.
    for r in rows.values():
        lib,name=r['pattern'].split('/');assert (H/(lib+'.pretty')/(name+'.kicad_mod')).is_file()
    j=json.loads(Path(drc).read_text());assert not j['violations'] and len(j['unconnected_items'])==415
    return {'parent':'e8072b0b27587d04509858c5c4117ad37cb692c1','old_sha256':sha(old),'new_sha256':sha(board_path),'all_old_native_footprint_raw_blocks_exact':636,'all_old_other_raw_blocks_exact':True,'old_UUIDs_netnames_footprints_models_unchanged':True,'fixed_21_refs_exact':sorted(FIXED),'new_footprints':13,'new_models':13,'new_front':10,'new_back':3,'new_unassigned_pads':26,'total_footprints':649,'total_pad_objects':5951,'distinct_old_assigned_nets':98,'old_assigned_pads':519,'front_total':193,'back_total':456,'mainboard_segments':0,'mainboard_routing_vias':0,'mainboard_zones':0,'min_new_native_courtyard_gap_mm':min(r['courtyard_gap_mm'] for r in checkrows),'min_new_HV_nominal_courtyard_gap_mm':min(r['courtyard_gap_mm'] for r in checkrows if r['ref'] in hv),'HV_packaging_gap_not_electrical_creepage_qualified':True,'back_BTB_escape_keepout_preserved':True,'actual_drc_violations':0,'expected_unconnected':415,'new_parts_DNP_excluded':True,'powerup_qualified':False,'parts':checkrows}
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--old');ap.add_argument('--oldmeta');ap.add_argument('--board',default=str(H/'SM128-mainboard.kicad_pcb'));ap.add_argument('--drc',default=str(H/'a36-layout-drc.json'));args=ap.parse_args()
    if args.old:
        result=verify(args.old,args.oldmeta,args.board,args.drc)
    else:
        with tempfile.TemporaryDirectory(prefix='a35-baseline-') as out:
            with contextlib.redirect_stdout(sys.stderr):generate(Path(out),a35_only=True)
            result=verify(Path(out)/'SM128-mainboard.kicad_pcb',Path(out)/'placement.json',args.board,args.drc)
    print(json.dumps(result,indent=2))
