#!/usr/bin/python3
"""A40 unrouted component placement source. No routing/fill generator is imported."""
from pathlib import Path
import argparse,json,pcbnew as p
from hx_placement import inventory
H=Path(__file__).resolve().parent
FIXED=set('U1 U21 U22 U23 U24 U26 J1 J2 J3 J4 J5 J6 J7 J8 J9 H1 H2 H3 H4 U27 U28 U56'.split())
def xy(x,y):return p.VECTOR2I(round((x+75)*1e6),round((y+75)*1e6))
def generate(output,a34_only=False,a35_only=False,a36_only=False,a37_only=False,a38_only=False,a39_only=False):
    board=p.LoadBoard(str(H/'A34-native-placement-template.kicad_pcb'))
    assert not list(board.GetTracks()) and not list(board.Zones())
    meta=json.loads((H/'a34-template-placement.json').read_text())
    records={a['ref']:a for a in meta['components']}
    refs={f.GetReference():f for f in board.GetFootprints()}
    assert len(refs)==len(records)==592
    for r in json.loads((H/'a34-layout-positions.json').read_text()):
        assert r['ref'] not in FIXED
        f=refs[r['ref']];a=records[r['ref']]
        assert (a['x'],a['y'],a['rot'],a['side'])==(r['old_x'],r['old_y'],r['old_rot'],r['old_side'])
        if r['side']!=a['side']:f.Flip(f.GetPosition(),True)
        f.SetOrientationDegrees(r['rot']);f.SetPosition(xy(r['x'],r['y']))
        for k in ('x','y','side','rot','w','d'):a[k]=r[k]
    labels=json.loads((H/'a34-label-positions.json').read_text())
    for obj in board.GetDrawings():
        if isinstance(obj,p.PCB_TEXT) and obj.GetText() in labels:
            obj.SetPosition(xy(*labels[obj.GetText()]))
    assert not list(board.GetTracks()) and not list(board.Zones())
    assert sum(len(list(f.Pads())) for f in board.GetFootprints())==5751
    assert len({pad.GetNetname() for f in refs.values() for pad in f.Pads() if pad.GetNetCode()})==98
    assert sum(pad.GetNetCode()>0 for f in refs.values() for pad in f.Pads())==519
    meta['revision']='HX470-P7-A34-UNROUTED'
    meta['mainboard_routing']={'segments':0,'vias':0,'zones':0,'assigned_pad_objects':519,'net_count':98,'status':'placement_only_no_routing'}
    if not a34_only:
        from placement_a35 import apply
        apply(board,meta['components'])
        assert not list(board.GetTracks()) and not list(board.Zones())
        assert sum(pad.GetNetCode()>0 for f in board.GetFootprints() for pad in f.Pads())==519
        meta['revision']='HX470-P7-A35-UNROUTED'
        if not a35_only:
            from placement_a36 import apply as apply_a36
            apply_a36(board,meta['components'])
            assert not list(board.GetTracks()) and not list(board.Zones())
            assert sum(pad.GetNetCode()>0 for f in board.GetFootprints() for pad in f.Pads())==519
            meta['revision']='HX470-P7-A36-UNROUTED'
            if not a36_only:
                from placement_a37 import apply as apply_a37
                apply_a37(board,meta['components'])
                assert not list(board.GetTracks()) and not list(board.Zones())
                assert sum(pad.GetNetCode()>0 for f in board.GetFootprints() for pad in f.Pads())==519
                meta['revision']='HX470-P7-A37-UNROUTED'
                if not a37_only:
                    from placement_a38 import apply as apply_a38
                    apply_a38(board,meta['components'])
                    assert not list(board.GetTracks()) and not list(board.Zones())
                    assert sum(pad.GetNetCode()>0 for f in board.GetFootprints() for pad in f.Pads())==519
                    meta['revision']='HX470-P7-A38-UNROUTED'
                    if not a38_only:
                        from placement_a39 import apply as apply_a39
                        apply_a39(board,meta['components'])
                        assert not list(board.GetTracks()) and not list(board.Zones())
                        assert sum(pad.GetNetCode()>0 for f in board.GetFootprints() for pad in f.Pads())==519
                        meta['revision']='HX470-P7-A39-UNROUTED'
                        if not a39_only:
                            from placement_a40 import apply as apply_a40
                            apply_a40(board,meta['components'])
                            meta['revision']='HX470-P7-A40-UNROUTED'
    output.mkdir(parents=True,exist_ok=True)
    p.SaveBoard(str(output/'SM128-mainboard.kicad_pcb'),board)
    (output/'placement.json').write_text(json.dumps(meta,indent=2)+'\n')
    inventory(output,meta['components'])
    if meta['revision']=='HX470-P7-A39-UNROUTED':
        from placement_a39 import write_bom
        write_bom(output,meta['components'])
    if meta['revision']=='HX470-P7-A40-UNROUTED':
        from placement_a40 import write_bom as write_a40_bom
        write_a40_bom(output,meta['components'])
    print(f'{len(list(board.GetFootprints()))} footprints, {sum(len(list(f.Pads())) for f in board.GetFootprints())} pad objects, 98 retained net names, 519 assigned pad objects, 0 segments / 0 vias / 0 zones')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,default=H);history=parser.add_mutually_exclusive_group();history.add_argument('--a34-only',action='store_true');history.add_argument('--a35-only',action='store_true');history.add_argument('--a36-only',action='store_true');history.add_argument('--a37-only',action='store_true');history.add_argument('--a38-only',action='store_true');history.add_argument('--a39-only',action='store_true')
    args=parser.parse_args();generate(args.output,args.a34_only,args.a35_only,args.a36_only,args.a37_only,args.a38_only,args.a39_only)
