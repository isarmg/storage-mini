"""Verify exact host A24 preservation and A26 local 12V branch netlist."""
import collections as C,hashlib,json,math,sys
from pathlib import Path
import pcbnew as p
R=Path(__file__).resolve().parent
G='GND';BUS='TRAY12_SRC'
def pp(z):return tuple(round(p.ToMM(a)-75,6) for a in z)
def trs(t):
 if isinstance(t,p.PCB_VIA):return ('via',pp(t.GetPosition()),t.GetWidth(p.F_Cu),t.GetDrillValue(),t.TopLayer(),t.BottomLayer(),t.GetNetname())
 s=tuple(sorted((pp(t.GetStart()),pp(t.GetEnd()))));return('track',s,t.GetWidth(),t.GetLayer(),t.GetNetname())
def net(f,n):return {q.GetNetname() for q in f.Pads() if q.GetNumber()==str(n) and (q.IsOnLayer(p.F_Cu) or q.IsOnLayer(p.B_Cu))}
def verify(b,pitch=28.,allow_master_a27=False):
 f={z.GetReference():z for z in b.GetFootprints()}
 for i,(j,u) in enumerate([('J5','U27'),('J6','U28'),('J9','U56')],1):
  P=f'TRAY{i}_';o=P+'12V';base=460+10*i;er=f'R{302+3*(i-1)}' if i<=2 else 'R491'
  for n,v in [(1,P+'EN'),(2,P+'OVLO'),(5,BUS),(6,o),(7,P+'DVDT'),(8,G),(9,P+'ILM')]:assert net(f[u],n)=={v},(u,n,net(f[u],n))
  assert all(net(f[u],z)=={''} for z in [3,4,10])
  assert net(f[j],1)=={o} and net(f[j],2)=={G};assert net(f[er],1)=={P+'EN'} and net(f[er],2)=={G}
  assert net(f[f'R{base+2}'],1)=={BUS} and net(f[f'R{base+2}'],2)=={P+'OVLO'} and net(f[f'R{base+3}'],1)=={P+'OVLO'} and net(f[f'R{base+3}'],2)=={G}
  assert net(f[f'R{base+4}'],1)=={P+'ILM'} and net(f[f'R{base+4}'],2)=={G}
  assert net(f[f'C{base+2}'],1)=={P+'DVDT'} and net(f[f'C{base+2}'],2)=={G}
  assert all(f[k].GetAttributes()&p.FP_DNP for k in (j,u,er,f'R{base+2}',f'R{base+3}',f'R{base+4}',f'C{base+2}'))
  assert all(q.GetNetname()!=P+'EN' for r,z in f.items() if r not in (u,er) for q in z.Pads())
 assert net(f['RS1'],2)=={BUS} and net(f['RS1'],1)==({'BUCK12_PRE_SHUNT'} if allow_master_a27 else {''}) and f['RS1'].GetAttributes()&p.FP_DNP
 if 'R547' in f:
  assert net(f['U9'],3)=={'BUCK12_CNFG'} and net(f['U9'],19)=={'BUCK12_EN_SAFE'}
 else:assert net(f['U9'],3)=={''} # pre-A32 no configuration
 assert [pp(f[z].GetPosition()) for z in ('J1','J8','J2')]==[(-pitch,-55.),(0.,-55.),(pitch,-55.)]
 assert pp(f['J9'].GetPosition())==(38.,-41.) and pp(f['U56'].GetPosition())==(38.,-48.75)
 return f
if __name__=='__main__':
 old=Path(sys.argv[1]);new=R/'SM128-mainboard.kicad_pcb';o=p.LoadBoard(str(old));b=p.LoadBoard(str(new));f=verify(b);of={z.GetReference():z for z in o.GetFootprints()}
 assert not(C.Counter(map(trs,o.GetTracks()))-C.Counter(map(trs,b.GetTracks())))
 original_assigned=0;changed=[]
 for r,a in of.items():
  z=f[r];assert z.GetPosition()==a.GetPosition() and z.GetOrientationDegrees()==a.GetOrientationDegrees() and z.GetLayer()==a.GetLayer(),r
  def sig(q):return(q.GetNumber(),pp(q.GetPosition()),tuple(q.GetSize()),tuple(q.GetDrillSize()),q.GetShape(),q.GetAttribute(),q.GetLayerSet().FmtBin())
  assert sorted(map(sig,a.Pads()))==sorted(map(sig,z.Pads())),r
  for q in a.Pads():
   if q.GetNetCode():assert any(sig(w)==sig(q) and w.GetNetname()==q.GetNetname() for w in z.Pads());original_assigned+=1
  if {q.GetNetname() for q in a.Pads()}!={q.GetNetname() for q in z.Pads()}:changed.append(r)
 def edge(board):
  rr=[]
  for z in board.GetDrawings():
   if z.GetLayer()!=p.Edge_Cuts:continue
   kind=z.GetShape();parts=[pp(z.GetStart()),pp(z.GetEnd())]
   if kind==p.SHAPE_T_BEZIER:parts+=[pp(z.GetBezierC1()),pp(z.GetBezierC2())]
   if kind==p.SHAPE_T_ARC:parts+=[pp(z.GetArcMid())]
   rr.append([kind,parts])
  return rr
 assert edge(o)==edge(b)
 d=json.load(open(sys.argv[2]));assert not d['violations'] and not d['unconnected_items']
 for z in b.Zones():
  if z.GetNetname() in (BUS,G):print('zone',z.GetNetname(),z.GetLayer(),z.GetFilledPolysList(z.GetLayer()).Area()/1e12,file=sys.stderr)
 result={'formal_parent':'5f0260b794972b58932ed7a2f4aecbd155068c04','old_pcb_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'new_pcb_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),'original_footprints_pos_and_pad_geometry_exact':len(of),'original_assigned_pads_exact':original_assigned,'original_copper_exact':len(o.GetTracks()),'new_footprints':len(f),'new_pad_objects':sum(z.GetPadCount() for z in f.values()),'new_copper_objects':len(b.GetTracks()),'changed_old_net_refs':sorted(changed),'new_footprint_refs':sorted(set(f)-set(of)),'native_edges_exact':True,'drc_violations':0,'drc_unconnected':0,'qualified_for_powerup':False}
 print(json.dumps(result,indent=2))
