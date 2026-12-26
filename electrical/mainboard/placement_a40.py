"""A40 group relocation: only U44/U45/U46 B-to-F, no circuit or net changes."""
from pathlib import Path
import pcbnew as p
H=Path(__file__).resolve().parent
MOVES={'U44':(-24.0,35.0,-28.5,20.5),'U45':(-18.5,35.0,-23.0,20.5),'U46':(-13.0,35.0,-17.5,20.5)}
UIDS={'U44':'bfc38e18-c181-4600-b911-1ba8a118a0c2','U45':'7e56cf0d-f14b-440c-b725-6d5d938c6ee3','U46':'a7c1bfb1-4708-4971-9ec0-dc39486c431d'}
def apply(board,items):
    refs={q.GetReference():q for q in board.GetFootprints()}
    rows={q['ref']:q for q in items}
    for r,(ox,oy,x,y) in MOVES.items():
        a=rows[r];f=refs[r]
        assert (a['x'],a['y'],a['side'],a['rot'],a['h'])==(ox,oy,'B',0,1.25)
        assert f.m_Uuid.AsString()==UIDS[r] and f.GetLayer()==p.B_Cu
        assert f.GetPadCount()==6 and all(q.GetNetCode()==0 for q in f.Pads())
        f.Flip(f.GetPosition(),True);f.SetOrientationDegrees(0)
        f.SetPosition(p.VECTOR2I(round((x+75)*1e6),round((y+75)*1e6)))
        a.update(x=x,y=y,side='F')
    return board
def write_bom(output,items):
    rows={q['ref']:q for q in items}
    lines=(H/'a39-placement-bom.csv').read_bytes().splitlines(keepends=True)
    for r,(ox,oy,x,y) in MOVES.items():
        assert (rows[r]['x'],rows[r]['y'],rows[r]['side'])==(x,y,'F')
        ii=[i for i,s in enumerate(lines) if s.startswith((r+',').encode())];assert len(ii)==1
        i=ii[0];s=lines[i];old=f',B,{ox:.1f},{oy:.1f},0,'.encode();new=f',F,{x:.1f},{y:.1f},0,'.encode()
        # CSV stores 35.0 and negative signed decimal coordinates.
        assert old in s,(r,s)
        lines[i]=s.replace(b'A37 native retained; unqualified',b'A40 rear-clearance relocation; unqualified',1).replace(old,new,1)
    (output/'a40-placement-bom.csv').write_bytes(b''.join(lines))
