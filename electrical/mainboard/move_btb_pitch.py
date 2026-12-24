"""Final production-intent mechanical location from shared design pitch; no net or DNP changes."""
import json
from pathlib import Path
import pcbnew as p
R=Path(__file__).resolve().parents[2]
PITCH=json.loads((R/'design.json').read_text())['shared_mainboard']['storage_data_btb_center_pitch_mm']
def apply(B,items):
    loc={'J1':-PITCH,'J8':0,'J2':PITCH}
    for q in items:
        ref=q['ref']
        if ref not in loc:continue
        f=B.FindFootprintByReference(ref)
        assert f.GetPadCount()==120 and all(not a.GetNetCode() for a in f.Pads())
        assert abs(p.ToMM(f.GetPosition().y)-75+55)<1e-6
        f.SetPosition(p.VECTOR2I(p.FromMM(75+loc[ref]),f.GetPosition().y))
        q['x']=loc[ref]
