"""A33 component-placement-only. Existing copper/pads/positions are unchanged.

Frozen candidate locations are read from the layout table. No route or zone fill is
performed. Trial footprints are excluded from production outputs and DNP.
"""
from pathlib import Path
import json, pcbnew as p
H=Path(__file__).resolve().parent

def apply(board, items, rows=None):
    if rows is None: rows=json.loads((H/'a33-placement-parts.json').read_text())
    by_ref={f.GetReference():f for f in board.GetFootprints()}
    for r in rows:
        ref,source=r['ref'],r['source']
        assert ref not in by_ref and source in by_ref
        src=by_ref[source]
        f=p.Cast_to_FOOTPRINT(src.Duplicate(False))
        if (f.GetLayer()==p.F_Cu)!=(r['side']=='F'):
            f.Flip(f.GetPosition(), True)
        f.SetOrientationDegrees(r.get('rot',0))
        f.SetPosition(p.VECTOR2I(round((r['x']+75)*1e6),round((r['y']+75)*1e6)))
        f.SetReference(ref);f.SetValue(r['value'])
        f.SetAttributes(f.GetAttributes()|p.FP_DNP|p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES)
        for pad in f.Pads():pad.SetNetCode(0)
        # Set a visible Fab reference; preserve library fab text where present.
        f.Reference().SetPosition(f.GetPosition())
        f.Reference().SetLayer(p.F_Fab if r['side']=='F' else p.B_Fab)
        f.Reference().SetVisible(True); f.Value().SetVisible(False)
        board.Add(f);by_ref[ref]=f
        a={k:r[k] for k in ('ref','value','x','y','w','d','h','side','rot','group','pattern')}
        a['pads']=len(list(f.Pads()));items.append(a)
    return board
