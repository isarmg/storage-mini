"""A39 physically local U16 VDDIO candidate. No new part, net, route or via."""
from pathlib import Path
import pcbnew as p
H=Path(__file__).resolve().parent
REF='C432'
OLD=(39.0,34.0)
NEW=(31.25,32.5)
UID='425c0ab2-cd5e-4d61-8988-cac11701f57c'
def apply(board,items):
    r=next(a for a in items if a['ref']==REF)
    f=next(q for q in board.GetFootprints() if q.GetReference()==REF)
    assert (r['x'],r['y'],r['side'],r['rot'],r['h'])==(*OLD,'B',0,.55)
    assert f.m_Uuid.AsString()==UID and f.GetLayer()==p.B_Cu and f.GetOrientationDegrees()==0
    assert f.GetPadCount()==2 and all(q.GetNetCode()==0 for q in f.Pads())
    assert not list(board.GetTracks()) and not list(board.Zones())
    f.SetPosition(p.VECTOR2I(round((NEW[0]+75)*1e6),round((NEW[1]+75)*1e6)))
    r['x'],r['y']=NEW
    return board
def write_bom(output,items):
    """Keep all historical A38 rows byte-identical except the relocated candidate."""
    r=next(a for a in items if a['ref']==REF)
    assert (r['x'],r['y'],r['side'],r['rot'],r['h'])==(*NEW,'B',0,.55)
    lines=(H/'a38-placement-bom.csv').read_bytes().splitlines(keepends=True)
    idx=[i for i,s in enumerate(lines) if s.startswith(b'C432,')]
    assert len(idx)==1
    i=idx[0];s=lines[i]
    assert b',B,39.0,34.0,0,' in s
    lines[i]=s.replace(b'A37 native retained; unqualified',b'A39 relocation; unqualified',1).replace(b',B,39.0,34.0,0,',b',B,31.25,32.5,0,',1)
    (output/'a39-placement-bom.csv').write_bytes(b''.join(lines))
