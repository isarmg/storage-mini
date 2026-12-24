"""Local disabled LM5149 half-bridge. Existing A28 reservoir, no upstream power.
Filled/capped via-in-pad fabrication is REQUIRED if ever assembled.
"""
import pcbnew as p,copy
from host12_a26 import pos,pad,xy
from host12_a26_route import Board
import route_host_a26 as rt
V='BUCK12_VIN'
S='BUCK12_SW'
G='GND'
# Exact native source pad centres and real drain/exposed metal regions.
VIP={
'QB1':{S:[(48.315,16.70275),(49.585,16.92),(50.855,16.70275)],
       V:[(48.05,19.30),(49.85,19.30),(48.05,21.0),(49.85,21.0)]},
'QB2':{G:[(47.965,23.90275),(49.235,23.90275)],
       S:[(47.70,26.50),(50.8,26.30),(47.70,28.30),(50.4,28.30)]},
'L5':{S:[(42.65,21.50),(44.05,21.50),(42.65,23.00),(44.05,23.00),(42.65,24.50),(44.05,24.50)]}}
def apply(b,items):
 B=Board(b);fs={f.GetReference():f for f in b.GetFootprints()}
 B.assign(fs['QB1'],{'1':S,'2':S,'3':S,'5':V})
 B.assign(fs['QB2'],{'1':G,'2':G,'3':G,'5':S})
 B.assign(fs['L5'],{'2':S})
 for r,ns in VIP.items():
  assert fs[r].GetAttributes()&p.FP_DNP
  for net,pts in ns.items():
   for a in pts:
    # 0.55/0.30 mm via for fine source terminals, 0.8/0.4 for large drain/inductor.
    small=r.startswith('QB') and len(pts)<=3
    B.via(net,a,.55 if small else .8,.30 if small else .4)
    v=next(t for t in b.GetTracks() if isinstance(t,p.PCB_VIA) and t.GetPosition()==xy(*a))
    v.SetFrontTentingMode(p.TENTING_MODE_TENTED);v.SetBackTentingMode(p.TENTING_MODE_TENTED)
    v.SetFillingMode(p.FILLING_MODE_FILLED);v.SetCappingMode(p.CAPPING_MODE_CAPPED)
 # Source fingers are electrically one net; wide land-to-land top copper.
 B.path(S,[(48.315,16.70275),(49.585,16.70275),(50.855,16.70275)],.55);B.path(G,[(47.965,23.90275),(49.235,23.90275),(50.505,23.90275)],.55)
 # Bootstrap/reference tap on the high-side source, not on the far end of the inductor.
 B.path(S,[(50,14.48),(50.20,15.15),(50.855,16.70275)],.30)
 # Actual local FET-to-inductor switch output and capacitor nearest diagonal.
 B.path(S,[(43.35,23.0),(43.35,25.0),(45.10,26.75),(48.6,27.395)],1.3)
 B.path(V,[(48.95,20.195),(51.15,19.3),(53.65,18.075)],.8)
 B.path(G,[(50.505,23.90275),(51.40,23.90275),(53.65,24.485)],.8)
 # Dual inner-layer low-impedance power routes; no oversized switched-node polygon.
 # Route input first; switch nets use In3/In5 only (In2 already carries LO).
 for layer in (p.In2_Cu,p.In3_Cu):
  for aa,bb in [((49.85,19.3),(55.35,18.075)),((49.85,21.0),(55.35,22.755))]:
   rt.connect(B,V,aa,bb,.9,layer,5)
  q=VIP['QB1'][V]
  for a,c in zip(q[::2],q[1::2]):B.path(V,[a,c],.65,layer)
  for a,c in zip(q,q[2:]):B.path(V,[a,c],.65,layer)
 for layer in (p.In3_Cu,p.In5_Cu):
  for aa,bb,w in [((48.315,16.70275),(44.05,21.5),.9),((44.05,24.5),(47.7,26.5),1.),((48.315,16.70275),(47.7,26.5),.9)]:
   rt.connect(B,S,aa,bb,w,layer,5)
  for r in ('QB1','QB2','L5'):
   q=VIP[r][S]
   if len(q)==3:B.path(S,q,.5,layer)
   else:
    for a,c in zip(q[::2],q[1::2]):B.path(S,[a,c],.65,layer)
    for a,c in zip(q,q[2:]):B.path(S,[a,c],.65,layer)
 # A physically local high-frequency 100V MLCC on rear between drain and return.
 # Actual C217 package/part already qualified as geometry, no guessed land.
 q=copy.deepcopy(next(z for z in items if z['ref']=='C217'))
 f=p.Cast_to_FOOTPRINT(fs['C217'].Duplicate(False))
 f.SetReference('C503');f.SetValue('Murata GCJ188R72A104KA01D 100nF 100V X7R / local hot-loop bypass / DNP')
 f.SetPosition(xy(49.45,22.40));f.SetOrientationDegrees(90);f.SetAttributes(f.GetAttributes()|p.FP_DNP)
 for z in f.Pads():z.SetNetCode(0)
 b.Add(f);B.assign(f,{'1':G,'2':V})
 q.update(ref='C503',x=49.45,y=22.4,rot=f.GetOrientationDegrees()%360,w=.8,d=1.6,value=f.GetValue(),group='12V_MASTER_A29')
 items.append(q)
 for k,n,d in [('1',G,(49.235,23.90275)),('2',V,(49.85,21.0))]:
  a=pos(pad(f,k).GetPosition());B.path(n,[a,d],.35,p.B_Cu)
 # True parallel local source/return path to nearest A28 100V caps.
 B.path(G,VIP['QB2'][G],.55,p.In8_Cu)
 rt.connect(B,G,(49.235,23.90275),(55.35,24.485),.9,p.In8_Cu,5)
 b.BuildConnectivity();p.ZONE_FILLER(b).Fill(b.Zones())
if __name__=='__main__':
 import sys,json
 from pathlib import Path
 b=p.LoadBoard(sys.argv[1]);m=json.load(open(Path(__file__).with_name('placement.json')));apply(b,m['components']);p.SaveBoard(sys.argv[2],b)
