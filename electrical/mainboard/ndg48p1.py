"""Renesas 9DBL08x3 NDG48P1: vendor PSC-4212-01 rev02 package land.
Sources https://www.renesas.com/en/document/dst/9dbl02x3-04x3-06x3-08x3-family-datasheet#page=31
Actual new copper: peripheral lands 0.55 x 0.20 mm, pitch 0.40,
centers on radius 2.875 (6.30 overall / 5.20 inner), EP 4.10 square.
Existing 3x3 paste subdivision 1.13 mm² each gives 68.36% of 4.10².
Package height 0.9±0.1, reserve 1.0 mm.
"""
from pathlib import Path
import pcbnew as p
import copy
LIB='SM128_Renesas'; NAME='NDG48P1_6x6_P0.4_EP4.10'
PIN_LABELS=['SADR_tri','HIBW_BYPM_LOBW_N','FB_DNC','FB_DNC_N','VDDR3.3','CLK_IN','CLK_IN_N','GNDR','GNDDIG','SCLK_3.3','SDATA_3.3','VDDDIG3.3','VDDIO','OE0_N','DIF0','DIF0_N','OE1_N','DIF1','DIF1_N','VDD3.3','VDDIO','GND','DIF2','DIF2_N','OE2_N','DIF3','DIF3_N','OE3_N','GNDA','VDDA3.3','LOS','DIF4','DIF4_N','OE4_N','DIF5','DIF5_N','OE5_N','VDD3.3','VDDIO','GND','DIF6','DIF6_N','OE6_N','DIF7','DIF7_N','OE7_N','VDDIO','CKPWRGD_PD_N','EP_GND']
GND=(8,9,22,29,40,49)
CORE=(12,20,38)
IO=(13,21,39,47)
ANALOG=(5,30)
DNC=(3,4)
PD=48;LOS=31
OUTPUT_PAIRS=((15,16),(18,19),(23,24),(26,27),(32,33),(35,36),(41,42),(44,45))
OE=(14,17,25,28,34,37,43,46)
def center(n):
 assert 1<=n<=49
 if n<=12:return (-2.875,-2.2+(n-1)*.4)
 if n<=24:return (-2.2+(n-13)*.4,2.875)
 if n<=36:return (2.875,2.2-(n-25)*.4)
 if n<=48:return (2.2-(n-37)*.4,-2.875)
 return (0.,0.)
def iu(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def save(folder):
 import re
 folder=Path(folder);folder.mkdir(exist_ok=True)
 old='QFN-48-1EP_6x6mm_P0.4mm_EP4.2x4.2mm'
 text=(Path('/usr/share/kicad/footprints/Package_DFN_QFN.pretty')/(old+'.kicad_mod')).read_text()
 text=text.replace('"'+old+'"','"'+NAME+'"')
 text=re.sub(r'\(descr "[^"]*"\)','(descr "Renesas NDG48P1 PSC-4212-01 Rev02 exact NSMD copper geometry")',text,count=1)
 # Preserve the generic library body graphics, footprint anchor, paste array
 # and orientation, while replacing ONLY manufacturer copper geometry.
 def edit(m):
  n=int(m.group(1));x,y=center(n)
  w,h=(4.1,4.1) if n==49 else (.55,.20) if n<=12 or 25<=n<=36 else (.20,.55)
  chunk=m.group(0);chunk=re.sub(r'\(at [^)]+\)',f'(at {x:g} {y:g})',chunk,count=1)
  chunk=re.sub(r'\(size [^)]+\)',f'(size {w:g} {h:g})',chunk,count=1)
  return chunk
 text=re.sub(r'\(pad "(\d+)"[\s\S]*?\n\t\)',edit,text)
 path=folder/(NAME+'.kicad_mod');path.write_text(text);return path
