"""Local same-net eFuse heat spreading. No change to placement, power approval or pad assignment."""
import pcbnew as p
from host12_a26_route import Board
from host12_a26 import xy,pos
REGIONS=[('U27',-39,-37.7,1),('U28',39,-32,2),('U56',38,-48.75,3)]
# Four new 0.60/0.30mm through vias per input/output region.
# Sites inside actual initial same-net filled polygons on all three target layers.
VIAS=[
 ('TRAY12_SRC',-38.5,-39.7),('TRAY12_SRC',-40.5,-40.7),('TRAY12_SRC',-38.5,-41.2),('TRAY12_SRC',-36,-41.2),
 ('TRAY1_12V',-38,-35.2),('TRAY1_12V',-40.5,-34.2),('TRAY1_12V',-39.5,-33.2),
 ('TRAY12_SRC',39.5,-34),('TRAY12_SRC',38,-34),('TRAY12_SRC',40.5,-35),('TRAY12_SRC',39,-35.5),
 ('TRAY2_12V',38.5,-30),('TRAY2_12V',41,-29.5),('TRAY2_12V',37.5,-29),('TRAY2_12V',38.5,-28),
 ('TRAY12_SRC',38.5,-50.75),('TRAY12_SRC',37,-50.75),('TRAY12_SRC',38,-52.25),('TRAY12_SRC',39.5,-52.25),
 ('TRAY3_12V',37.5,-46.75),('TRAY3_12V',39,-46.75),('TRAY3_12V',36,-47.25),('TRAY3_12V',36.5,-45.75),('GND',35.1,-50.9),
]
def apply(b):
 B=Board(b)
 for ref,x,y,i in REGIONS:
  out=f'TRAY{i}_12V'
  # Split source and output so copper does not bypass eFuse.
  # Real escape traces remain intact; zones clip to the board and all other pads.
  B.zone('TRAY12_SRC',p.F_Cu,[(x-8,y-6.5),(x+8,y-6.5),(x+8,y-.45),(x-8,y-.45)])
  B.zone(out,p.F_Cu,[(x-8,y+.45),(x+8,y+.45),(x+8,y+6.5),(x-8,y+6.5)])
  for layer in (p.In3_Cu,p.In5_Cu):
   B.zone(out,layer,[(x-7,y+.6),(x+7,y+.6),(x+7,y+6),(x-7,y+6)])
 for n,x,y in VIAS:
  B.via(n,(x,y),.6,.3)
  v=next(t for t in b.GetTracks() if isinstance(t,p.PCB_VIA) and t.GetPosition()==xy(x,y))
  v.SetIsFree(True)
  v.SetFrontTentingMode(p.TENTING_MODE_TENTED)
  v.SetBackTentingMode(p.TENTING_MODE_TENTED)
 b.BuildConnectivity()
 p.ZONE_FILLER(b).Fill(b.Zones())
if __name__=='__main__':
 import sys
 b=p.LoadBoard(sys.argv[1]);apply(b);p.SaveBoard(sys.argv[2],b)
