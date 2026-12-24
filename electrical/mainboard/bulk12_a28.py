"""A28 local input/output energy storage; no source connection or FET release."""
import pcbnew as p
from host12_a26 import pos,pad
from host12_a26_route import Board
import route_host_a26 as rt
V='BUCK12_VIN'; O='TRAY12_SRC'; G='GND'
INPUT=('C90','C424','C425','C426','C427')
OUTPUT=('C89','C91','C92')
PARTS={**{r:('TDK C3216X7R2A105K160AA 1uF 100V X7R / DNP',1.8) for r in INPUT},
       **{r:('Murata GRM31CC71E226ME15L 22uF 25V X7S / DNP',2.0) for r in OUTPUT}}
# Each pad escape has a separate through via outside the solder land.
P={
'C90':((51.825,14.20),(55.9,12.9)),
'C424':((55.35,18.075),(55.35,15.125)),
'C425':((55.35,22.755),(55.35,19.805)),
'C426':((55.35,27.435),(55.35,24.485)),
'C427':((55.35,32.115),(55.35,29.165)),
'C89':((53.525,37.9),(55.9,38.0)),
'C91':((48.525,36.0),(51.475,39.0)),
'C92':((40.525,33.0),(43.475,30.0))
}
def apply(b,items):
 B=Board(b);fs={f.GetReference():f for f in b.GetFootprints()};meta={i['ref']:i for i in items}
 for r in PARTS:
  f=fs[r]; n=V if r in INPUT else O
  B.assign(f,{'1':n,'2':G})
  f.SetValue(PARTS[r][0]);f.SetAttributes(f.GetAttributes()|p.FP_DNP)
  oldheight=meta[r]['h']
  model=list(f.Models())[0]
  model.m_Scale.z=PARTS[r][1]/oldheight
  f.Models().clear();f.Models().append(model)
  meta[r].update(value=f.GetValue(),h=PARTS[r][1])
  for k,net in enumerate((n,G),1):
   a=pos(pad(f,str(k)).GetPosition());v=P[r][k-1]
   B.track(net,a,v,.65);B.via(net,v,.7,.35)
 # Two broad internal input distribution paths. Distinct from output / shunt.
 for layer in (p.In2_Cu,p.In3_Cu):
  for a,c in zip(INPUT,INPUT[1:]):
   rt.connect(B,V,P[a][0],P[c][0],.70,layer,4)
 # Existing low-current controller VIN bypass node only, not upstream.
 rt.connect(B,V,(46.25,15.4),P['C90'][0],.25,p.In2_Cu,5)
 # Local ground return on an internal layer, referenced to actual U9 ground.
 for a,c in zip(INPUT,INPUT[1:]):
  rt.connect(B,G,P[a][1],P[c][1],.7,p.In8_Cu,5)
 rt.connect(B,G,(42.4,9.6),P['C90'][1],.4,p.In8_Cu,5)
 for a,c in [('C427','C89'),('C89','C91'),('C91','C92')]:
  rt.connect(B,G,P[a][1],P[c][1],.7,p.In8_Cu,5)
 for a,c in [('C89','C91')]:
  rt.connect(B,O,P[a][0],P[c][0],.8,p.In4_Cu,4)
 rt.connect(B,O,(52.5,34.7),P['C91'][0],.8,p.In4_Cu,5)
 # Output and ground planes actually connect through these vias; verify after fill.
 b.BuildConnectivity();p.ZONE_FILLER(b).Fill(b.Zones())
if __name__=='__main__':
 import sys,json
 from pathlib import Path
 b=p.LoadBoard(sys.argv[1]);m=json.load(open(Path(__file__).with_name('placement.json')));apply(b,m['components']);p.SaveBoard(sys.argv[2],b)
