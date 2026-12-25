#!/usr/bin/python3
"""A6 auxiliary reservoir and diode OR candidate; A3 original remains separately intact."""
import pathlib,json,pcbnew as p
R=pathlib.Path(__file__).resolve().parent;D=R.parent;S=D/'interlock-a3'/'auxiliary'
NAME='DOCK-AUX-HOLD-A6'
B=p.LoadBoard(str(S/'DOCK-AUX-INTEGRATED-A3.kicad_pcb'));P=json.loads((S/'parts.json').read_text());A={r['ref']:r for r in P};F={f.GetReference():f for f in B.GetFootprints()};N={n.GetNetname():n for n in B.GetNetsByNetcode().values()};O=json.loads((S/'outline.json').read_text());ox,oy,_=O['origin']
def V(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def net(n):
 if n not in N:N[n]=p.NETINFO_ITEM(B,n);B.Add(N[n])
 return N[n]
def update(ref,changes):
 f=F[ref];a=A[ref]
 for k,v in changes.items():
  a['pins'][k]=v
  for pad in f.Pads():
   if pad.GetNumber()==k:pad.SetNet(net(v))
io=p.PCB_IO_KICAD_SEXPR()
removed=[]
def replace(ref,value,footprint,x,y,ang,w,d,h,pins,source):
 a=A.get(ref,{}).copy()
 if ref in F:
  old=F.pop(ref);removed.append(old);B.Remove(old);P.remove(A.pop(ref))
 f=io.FootprintLoad(str(R/'DOCK_HOLD_A6.pretty'),footprint); assert f is not None
 if not hasattr(f,'SetFPID'):f=p.Cast_to_FOOTPRINT(f)
 f.SetFPID(p.LIB_ID('DOCK_HOLD_A6',footprint));f.SetReference(ref);f.SetValue(value);f.SetPosition(V(x,y));f.SetOrientationDegrees(ang);f.SetAttributes(f.GetAttributes()|p.FP_DNP);f.Reference().SetVisible(False);f.Value().SetVisible(False)
 for pad in f.Pads():
  n=pad.GetNumber()
  if n in pins:pad.SetNet(net(pins[n]))
 B.Add(f);F[ref]=f
 a.update(ref=ref,value=value,footprint='DOCK_HOLD_A6:'+footprint,x=x,y=y,gx=ox+x,gy=oy+y,angle=ang,w=w,d=d,h=h,height=h,dnp=True,pins=pins,source=source,source_group='HOLD_A6',source_ref=ref)
 P.append(a);A[ref]=a
CAP='https://www.chemi-con.co.jp/en/products/detail-condenser.php?part_number=EMZT250ARA122MJA0G'
DIO='https://assets.nexperia.com/documents/data-sheet/PMEG60T10ELP-Q.pdf'
for ref in ('C611','C612','C613','C614','C615','C616'):
 a=A[ref]
 replace(ref,'EMZT250ARA122MJA0G 1200uF 25V','NC_MZT_JA0_A',a['x']-(.5 if ref=='C612' else 0),a['y']+(.5 if ref in ('C611','C612') else 0),90,11.2,10.5,10.5,{'1':'HOLD_RESERVOIR','2':'GND'},CAP)

# Three actual independent rectifiers. No normal supply current flows in charge resistor;
# capacitor discharge cannot feed AUX_12V through either healthy reverse-block diode.
for ref,x,y,ang,pins in [('D601',6,22,0,{'1':'HOLD_HOLD_CHARGE','2':'AUX_12V'}),('D602',3.5,16,90,{'1':'HOLD_12V','2':'AUX_12V'}),('D603',23,20,90,{'1':'HOLD_12V','2':'HOLD_RESERVOIR'})]:
 replace(ref,'PMEG60T10ELP-Q 60V 1A Schottky','NX_CFP5_SOD128',x,y,ang,5,2.7,1.1,pins,DIO)

# One additional JA0 within the actual board, not a fifth board. Necessary local
# eFuse support/copper-free harness lands move by the minimum verified amount.
def move(ref,x,y):
 a=A[ref];a['hold_a6_moved_from']=[a['gx'],a['gy']];a.update(x=x,y=y,gx=x+ox,gy=y+oy);F[ref].SetPosition(V(x,y))
move('Q801',39.95,41.5)
move('C801',36,35.3)
replace('C617','EMZT250ARA122MJA0G 1200uF 25V','NC_MZT_JA0_A',30.5,44.5,90,11.2,10.5,10.5,{'1':'HOLD_RESERVOIR','2':'GND'},CAP)
move_refs=('TP807','TP610','TP604','TP605','TP801','TP802')
def rect(f):
 b=f.GetCourtyard(p.F_CrtYd).BBox()
 if b.GetWidth()<=0:b=f.GetBoundingBox(False,False)
 return tuple(p.ToMM(v)for v in (b.GetX(),b.GetY(),b.GetRight(),b.GetBottom()))
def separate(a,b,gap=.2):return a[2]+gap<=b[0] or a[0]-gap>=b[2] or a[3]+gap<=b[1] or a[1]-gap>=b[3]
def inside(q):
 x1,y1,x2,y2=q
 return x1>=.35 and y1>=.35 and x2<=93.65 and y2<=51.65 and (x2<=24.15 or y1>=6.35) and (x1>=13.35 or y2<=46.65)
occ={r:rect(f) for r,f in F.items() if r not in move_refs}
for ref in move_refs:
 f=F[ref];a=A[ref];q=rect(f);q=(q[0]-a['x'],q[1]-a['y'],q[2]-a['x'],q[3]-a['y'])
 candidates=sorted(((x-a['x'])**2+(y-a['y'])**2,x,y)for x in [i*.25 for i in range(2,375)]for y in [i*.25 for i in range(2,207)])
 for _,x,y in candidates:
  z=(q[0]+x,q[1]+y,q[2]+x,q[3]+y)
  if inside(z) and all(separate(z,b)for b in occ.values()):
   move(ref,x,y);occ[ref]=rect(f);break
 else:raise ValueError(ref)

update('R601',{'2':'HOLD_RESERVOIR'})
update('R612',{'1':'HOLD_RESERVOIR'})
assert not len(B.GetTracks()) and not len(B.Zones())
p.SaveBoard(str(R/(NAME+'.kicad_pcb')),B)
(R/'parts.json').write_text(json.dumps(P,indent=2)+'\n');(R/'outline.json').write_text(json.dumps(O,indent=2)+'\n')
