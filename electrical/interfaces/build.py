"""Export KiCad functional sheets and a logical pin allocation. No physical pinout."""
import csv, json
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
P=Path(__file__).resolve().parent
def uid(s):return str(uuid5(NAMESPACE_URL,'SM128-L50/interfaces/'+s))
src={
 '01-USB-C-DP':[
  ('B1','386H TCSS', ['SYS_AON','EC_MODE'],['TCSS_HS4','USB2_D','AUX_LS','EC_IRQ']),
  ('B2','Common PCB high-speed section',['TCSS_HS4','USB2_D','AUX_LS','EC_MODE','USBC_5V'],['HOST_HS4','BOARD_USB2','BOARD_AUX','PORT_CTRL','PORT5V']),
  ('B3','PS8835 retimer on main PCB',['HOST_HS4','BOARD_AUX','RT_CTRL','IO_3V3','IO_0V9'],['PORT_HS4','PORT_SBU']),
  ('B4','CCG8S PD on main PCB',['PORT_CTRL','PORT_CC'],['RT_CTRL','VBUS_SW_EN','EC_IRQ']),
  ('B5','5V source and local rails',['PORT5V','VBUS_SW_EN'],['VBUS_5V_OUT','IO_3V3','IO_0V9']),
  ('B6','J4 direct flag USB-C data',['PORT_HS4','BOARD_USB2','PORT_SBU','VBUS_5V_OUT'],['PORT_CC']),
  ('B7','J3 direct flag USB-C / EPR',['PD_SINK_ONLY'],['EPR_CC','VBUS_RAW']),
  ('B8','TPS26750A + TPD4S480',['EPR_CC','VBUS_RAW'],['PD_VALID','EPR_VIN_PROTECTED']),
 ],
 '02-Power':[
  ('B1','EPR 48V front end',['EPR_VIN_PROTECTED','PD_VALID'],['EXT_A','CHG_IN']),
  ('B2','8S pack + BQ76942',['CHG_BAT','PACK_CTRL'],['PACK_BMS_OUT','PACK_TELEMETRY']),
  ('B3','J7 power BTB + copper FPC',['PACK_BMS_OUT'],['BAT_B']),
  ('B4','BQ25756 charge branch',['CHG_IN','CHARGE_EN'],['CHG_BAT']),
  ('B5','Priority / reverse block',['EXT_A','BAT_B','PD_VALID','SLEEP'],['VIN_SYS','SRC_STATUS']),
  ('B6','LM5149 12V buck',['VIN_SYS','EN_12V'],['SYS12V','PGOOD_12V']),
  ('B7','EC and standby / policy',['PD_VALID','PACK_TELEMETRY','SRC_STATUS','PGOOD_12V','TRAY_ID'],['EN_12V','CHARGE_EN','PACK_CTRL','BAY_GATE','SYS_AON']),
  ('B8','Rail distribution',['SYS12V','BAY_GATE'],['J5_BAY_A_12V','J6_BAY_B_12V','CPU_VRM_IN','USBC_5V']),
 ],
 '03-NVMe':[
  ('B1','386H root ports',['CLK_REQ','SSC_REF_SRC'],['BAY_A_8_LANES','BAY_B_8_LANES','PERST_10']),
  ('B2','J1 / tray A flex',['BAY_A_8_LANES','PERST_10','SSC_REF_SRC'],['TRAY_A_LINKS','TRAY_A_SB','CLK_REQ']),
  ('B3','J2 / tray B flex',['BAY_B_8_LANES','PERST_10','SSC_REF_SRC'],['TRAY_B_LINKS','TRAY_B_SB','CLK_REQ']),
  ('B4','J5 / J6 separate power',['J5_BAY_A_12V','J6_BAY_B_12V'],['TRAY_12V_MATCHED']),
  ('B5','Variant A: 5 M.2 / tray',['TRAY_A_OR_B_LINK','TRAY_A_OR_B_SB','TRAY_12V_MATCHED'],['M2_NVME_X4_X1','M2_ID']),
  ('B6','Variant B: 3 E1.S / tray',['TRAY_A_OR_B_LINK','TRAY_A_OR_B_SB','TRAY_12V_MATCHED'],['E1S_NVME_X4_X1','E1S_ID']),
  ('B7','M.2: 3.3V buck / five eFuses',['TRAY_12V_MATCHED','M2_ID'],['M2_3V3_5_SLOTS']),
  ('B8','E1.S: 12V + 3.3Vaux',['TRAY_12V_MATCHED','E1S_ID'],['E1S_12V_3_SLOTS','E1S_3V3_AUX']),
 ],
 '04-CPU-Memory':[
  ('B1','386H package (no ball map)',['CPU_CORE_DOMAINS','CLOCK_RESET','LP5X_CH0_CH3','LP5X_CH4_CH7'],['TCSS','PCIE_ROOT','CPU_PWR_REQ']),
  ('B2','96GB LPDDR5X, x32 ODP x4',['MEM_RAILS','MEM_RESET','SA_CLOCK_CONTROL'],['LP5X_CH0_CH3','LP5X_CH4_CH7']),
  ('B3','CPU multiphase VRM',['CPU_VRM_IN','CPU_PWR_REQ','VR_EN'],['CPU_CORE_DOMAINS','VR_PGOOD']),
  ('B4','Memory PMIC / regulator',['SYS_AON','MEM_EN'],['MEM_RAILS','MEM_PGOOD']),
  ('B5','EC + power sequencing',['SYS_AON','VR_PGOOD','MEM_PGOOD','SOURCE_OK'],['VR_EN','MEM_EN','MEM_RESET','PLAT_RESET']),
  ('B6','Reference oscillator / reset',['PLAT_RESET','SYS_AON'],['CLOCK_RESET','SA_CLOCK_CONTROL']),
  ('B7','SPI boot flash / recovery',['SYS_AON','PLATFORM_SPI'],['RECOVERY_READY']),
  ('B8','Debug / production test',['RECOVERY_READY','SYS_AON'],['TEST_PADS']),
 ],

}
def fx(z=1.27, extra=''):return f'(effects (font (size {z} {z})) {extra})'
def render(name,blocks):
 root=uid(name); s=[f'(kicad_sch (version 20250114) (generator eeschema) (uuid "{root}") (paper "A3")',
  f'(title_block (title "SM128-L50 | {name} — functional interconnect") (rev "C") (company "Storage Mini | 96 GB"))','(lib_symbols']
 for r,title,ins,outs in blocks:
  ident='SM128:'+r
  s += [f'(symbol "{ident}" (pin_names (offset 0.8)) (pin_numbers hide) (exclude_from_sim yes) (in_bom no) (on_board no)',
        f'(property "Reference" "B" (at 0 22.86 0) {fx()}) (property "Value" "{title}" (at 0 19.05 0) {fx()})',
        f'(symbol "{r}_0_1" (rectangle (start -30.48 16.51) (end 30.48 -6.35) (stroke (width 0.254) (type default)) (fill (type background))))',
        f'(symbol "{r}_1_1"']
  num=0
  for direction,names in [(0,ins),(180,outs)]:
   x=(-1 if direction==0 else 1)*35.56
   for i,n in enumerate(names):
    num+=1
    s.append(f'(pin passive line (at {x} {12.7-i*3.81:.2f} {direction}) (length 5.08) (name "{n}" {fx(.90)}) (number "{num}" {fx(.8)}))')
  s.extend([')',')'])
 s.append(')')
 for k,(r,title,ins,outs) in enumerate(blocks):
  x=[107.95,308.61][k%2]; y=[68.58,114.30,160.02,205.74][k//2]
  a=uid(name+r)
  s += [f'(symbol (lib_id "SM128:{r}") (at {x} {y} 0) (unit 1) (exclude_from_sim yes) (in_bom no) (on_board no) (dnp no) (uuid "{a}")',
        f'(property "Reference" "{r}" (at {x-29.21:.2f} {y-21.59:.2f} 0) {fx(1.15,"(justify left)")})',
        f'(property "Value" "{title}" (at {x:.2f} {y-19.05:.2f} 0) {fx(2)})']
  for i in range(len(ins)+len(outs)):s.append(f'(pin "{i+1}" (uuid "{uid(name+r+str(i))}"))')
  s.append(f'(instances (project "{name}" (path "/{root}" (reference "{r}") (unit 1)))) )')
  for side,nets in [(-1,ins),(1,outs)]:
   for i,net in enumerate(nets):
    xx=x+side*35.56; yy=y-12.7+i*3.81; end=xx+side*8.89
    s.append(f'(wire (pts (xy {xx:.2f} {yy:.2f}) (xy {end:.2f} {yy:.2f})) (stroke (width 0) (type default)) (uuid "{uid(name+r+net+"wire")}"))')
    ang=0 if side==1 else 180
    s.append(f'(label "{net}" (at {end:.2f} {yy:.2f} {ang}) {fx(1,"(justify left bottom)")} (uuid "{uid(name+r+net+"label")}"))')
 s.append(f'(text "FUNCTIONAL NETS ONLY | Cable/ball/pad numbers are not mapped | See DESIGN.md" (at 22.86 31.75 0) {fx(2,"(justify left)")} (uuid "{uid(name+"note")}"))')
 s.append(')')
 (P/(name+'.kicad_sch')).write_text('\n'.join(s)+'\n')
for page,blocks in src.items():render(page,blocks)
rows=[]
for tray in 'AB':
 for slot,lanes in enumerate([4,1,1,1,1]):
  for lane in range(lanes):
   for sig in ['HOST_TX','HOST_RX']:
    rows.append((tray,slot,lane,sig,f'{tray}_S{slot}_L{lane}_{sig}', '5' if slot==0 else '4'))
 for slot in range(5):
  for sig in ['PERST_N','CLKREQ_N']:
   rows.append((tray,slot,'',sig,f'{tray}_S{slot}_{sig}','sideband'))
 for sig in ['REFCLK_PAIR','BOARD_ID','SMBUS_SCL','SMBUS_SDA','GND_RETURN']:
  rows.append((tray,'','',sig,f'{tray}_{sig}','shared'))
with (P/'NVMe-logical-net-assignments.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['tray','slot','lane','signal','logical_net','pcie_generation']);w.writerows(rows)
(P/'functional-nets.json').write_text(json.dumps(src,indent=2)+'\n')
