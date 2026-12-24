"""Explicit local REFCLK ground priority only; preserve all earlier zone priorities.
Can be used after original A30 creation, or to regenerate its already validated candidate."""
import pcbnew as p
from host12_a26 import pos
LOCAL={(-32.45,-44.45),(25.55,-44.45)}
def apply(b,refill=False):
 zz=[z for z in b.Zones() if z.GetLayer()==p.F_Cu and z.GetNetname()=='GND' and pos(z.GetPosition()) in LOCAL]
 assert len(zz)==2
 for z in zz:z.SetAssignedPriority(1)
 if refill:b.BuildConnectivity();p.ZONE_FILLER(b).Fill(b.Zones())
if __name__=='__main__':
 import sys
 b=p.LoadBoard(sys.argv[1]);apply(b,True);p.SaveBoard(sys.argv[2],b)
