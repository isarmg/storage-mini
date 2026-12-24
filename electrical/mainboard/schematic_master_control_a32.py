"""Power-only KiCad schematic generated from physical A32 pin assignments.
The explicit nets in place.py, buck12_control.py and buck12_a32.py
are canonical; this readback avoids unsynchronized guessed pin diagrams.
"""
from pathlib import Path
from uuid import uuid5,NAMESPACE_URL
import csv,pcbnew as p
import ndg48p1 as nd
H=Path(__file__).resolve().parent
b=p.LoadBoard(str(H/'SM128-mainboard.kicad_pcb'))
f={x.GetReference():x for x in b.GetFootprints()}
def uid(s):return str(uuid5(NAMESPACE_URL,'SM128/A32/power/'+s))
def esc(s):return s.replace('\\','\\\\').replace('"','\\"')
def fx(z=1.27,extra=''):return f'(effects (font (size {z} {z})) {extra})'
def pins(ref):
 obj=f[ref];ret={}
 for q in obj.Pads():
  n=q.GetNumber();v=q.GetNetname()
  if not n:continue
  if not n.isdecimal():continue
  ret[n]=v
 return sorted(ret.items(),key=lambda v:int(v[0]))
def pinname(ref,n):
 k=int(n)
 if ref in ('U10','U11'):return nd.PIN_LABELS[k-1]
 if ref in ('U57','U58'):return ['OUT','OUT','NC_GND','GND','EN','NC_GND','IN','IN','EP_GND'][k-1]
 if ref=='U59':return ['GND','EN','VIN','RT_SYNC','FB','PG','BOOT','SW','EP_GND'][k-1]
 if ref=='L17':return '5V_COLD' if k==1 else 'SW'
 if ref=='F2':return 'VIN_SOURCE' if k==1 else 'CLOCK_FUSED_IN' 
 if ref=='U9':return ['AVSS','INJ','CNFG','RT','EXTCOMP','FB','AGND','VDDA','VCC','PGND','LO','VIN','HO','SW','CBOOT','VCCX','PG/SYNCOUT','PFM/SYNC','EN','ISNS+','VOUT','AEFVDDA','SENSE','REFAGND','EP'][k-1]
 if ref in ('QB1','QB2'):return ['S','S','S','G','D'][k-1]
 if ref=='L5':return 'cold' if k==1 else 'SW'
 if ref=='RS1':return 'upstream' if k==1 else 'downstream'
 if ref.startswith('J'):return 'contact'
 return '~'
def make(name,refs,cols=6):
 root=uid(name);s=[f'(kicad_sch (version 20250114) (generator eeschema) (uuid "{root}") (paper "A1")',f'(title_block (title "{name} | power pins only, DNP engineering") (rev "A32"))','(lib_symbols']
 specs={}
 for ref in refs:
  pp=pins(ref)
  if not pp:continue
  half=(len(pp)+1)//2
  left,right=pp[:half],pp[half:]
  bodyw=12.7 if len(pp)<=2 else 22.86
  ph=max(3.81,(half-1)*1.27+2.54)
  specs[ref]=(left,right,bodyw,ph)
  val=esc(f[ref].GetValue().split(' | ')[0])
  s += [f'(symbol "SM128_A32:{ref}" (pin_names (offset 0.6)) (exclude_from_sim yes) (in_bom yes) (on_board yes)',
        f'(property "Reference" "{ref[0]}" (at 0 {ph+6.35:.2f} 0) {fx(1.3)}) (property "Value" "{val}" (at 0 {ph+3.81:.2f} 0) {fx(1.0)})',
        f'(symbol "{ref}_0_1" (rectangle (start {-bodyw:.2f} {ph:.2f}) (end {bodyw:.2f} {-ph:.2f}) (stroke (width 0.254) (type default)) (fill (type background))))',
        f'(symbol "{ref}_1_1"']
  for side,seq in [(-1,left),(1,right)]:
   for i,(n,net) in enumerate(seq):
    yy=(len(seq)-1)*1.27-i*2.54;xx=side*(bodyw+5.08)
    s.append(f'(pin passive line (at {xx:.2f} {yy:.2f} {0 if side<0 else 180}) (length 5.08) (name "{pinname(ref,n)}" {fx(.9)}) (number "{n}" {fx(.9)}))')
  s+=[')',')']
 s+=[')']
 for i,ref in enumerate(refs):
  if ref not in specs:continue
  left,right,w,h=specs[ref];x=65+130*(i%cols);y=62+78*(i//cols)
  val=esc(f[ref].GetValue().split(' | ')[0]);fp=str(f[ref].GetFPID().GetLibItemName())
  dnp='yes' if f[ref].GetAttributes()&p.FP_DNP else 'no'
  s += [f'(symbol (lib_id "SM128_A32:{ref}") (at {x} {y} 0) (unit 1) (exclude_from_sim yes) (in_bom yes) (on_board yes) (dnp {dnp}) (uuid "{uid(name+ref)}")',
        f'(property "Reference" "{ref}" (at {x} {y-h-6.35:.2f} 0) {fx(1.3)})',
        f'(property "Value" "{val}" (at {x} {y-h-3.81:.2f} 0) {fx(1.0)})',
        f'(property "Footprint" "{str(f[ref].GetFPID().GetLibNickname())}:{fp}" (at {x} {y} 0) {fx(1.0,"(hide yes)")})']
  for n,net in left+right:s.append(f'(pin "{n}" (uuid "{uid(name+ref+n)}"))')
  s.append(f'(instances (project "{name}" (path "/{root}" (reference "{ref}") (unit 1)))) )')
  for side,seq in [(-1,left),(1,right)]:
   for j,(n,net) in enumerate(seq):
    yy=y-((len(seq)-1)*1.27-j*2.54);xx=x+side*(w+5.08)
    if not net:
     s.append(f'(no_connect (at {xx:.2f} {yy:.2f}) (uuid "{uid(name+ref+n+"NC")}"))');continue
    end=xx+side*3.81
    s.append(f'(wire (pts (xy {xx:.2f} {yy:.2f}) (xy {end:.2f} {yy:.2f})) (stroke (width 0) (type default)) (uuid "{uid(name+ref+n+"wire")}"))')
    s.append(f'(label "{esc(net)}" (at {end:.2f} {yy:.2f} {0 if side==1 else 180}) {fx(.95,"(justify left bottom)")} (uuid "{uid(name+ref+n+"label")}"))')
 s.append(f'(text "Actual master control pin readback. Single-phase CNFG, external Type-II compensation and local PG monitor. No protected upstream source; EN default low. No EC permit, no power-up." (at 22.86 24.13 0) {fx(2,"(justify left)")} (uuid "{uid(name+"note")}"))')
 s.append(')');(H/(name+'.kicad_sch')).write_text('\n'.join(s)+'\n')
refs=['U9','R206','C206','C561','R547','R548','R549','TP9','R501','R502','R203','R217','R205','R218','C204','C207','C205','C218','C217','C219','QB1','QB2','L5','RS1','C89','C91','C92']
make('SM128-A32-master-control',refs)
with (H/'a32-master-control-pins.csv').open('w',newline='') as fd:
    w=csv.writer(fd);w.writerow(['reference','pin','manufacturer_pin_function','actual_PCB_net','DNP'])
    for ref in refs:
       for n,net in pins(ref):w.writerow([ref,n,pinname(ref,n),net,bool(f[ref].GetAttributes()&p.FP_DNP)])
