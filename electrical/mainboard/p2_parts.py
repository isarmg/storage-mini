"""P2 proposed land patterns. All dimensions/positions mm, common top-view datum.
The role passed by P1 is retained as a placement constraint, not a net assignment.
"""
from dataclasses import dataclass

@dataclass(frozen=True)
class Trial:
    mpn: str
    pattern: str
    size: tuple
    pins: int
    role: str
    rotation: int = 0

trials={}
def add(refs,*args):
    for ref in refs.split():
        assert ref not in trials
        trials[ref]=Trial(*args)

sot='Package_TO_SOT_SMD/'
ti='SM128_TI/TI_'
qfn='Package_DFN_QFN/QFN-48-1EP_'
add('J1 J2 J8','Hirose DF40C-120DS-0.4V(51)','Connector_Hirose_DF40/Hirose_DF40C-120DS-0.4V_2x60_P0.4mm',
    (27.0,3.9,1.5),120,'PCIe flex / pair map and channel unqualified')
for ref,angle in [('J5',270),('J6',90)]:
    add(ref,'Molex 205338-0002','Connector_Molex/Molex_Pico-Lock_205338-0002_1x02-1MP_P2.00mm_Horizontal',
        (8.4,9.2,2.6),2,'12V harness / outward cable exit',angle)
add('U12','STM32G0B1CEU6',qfn+'7x7mm_P0.5mm_EP5.6x5.6mm',(7.1,7.1,.65),49,'management / sequencing, EC interface TBD')
add('U16','CYPD8125-48LDXI',qfn+'6x6mm_P0.4mm_EP4.6x4.6mm',(6.1,6.1,.6),49,'USB-C PD')
add('U18 U51','TPD4E02B04DQAR',ti+'DQA0010A',(1.1,2.6,.55),10,'signal ESD, channel loss TBD')
for refs,role in [('U27 U28','12V tray'),('U17','5V VBUS')]:
    add(refs,'TPS259470LRPWR',ti+'RPW0010A',(2.1,2.1,1),10,role+' isolation')
add('U29 U30 U32','SN74LVC1G08DCKR',sot+'SOT-353_SC-70-5',(2.4,2.15,1.1),5,'reset qualification AND gate')
add('U47','TPS3700DDCR',sot+'TSOT-23-6',(3.1,3.1,1.1),6,'DRV window comparator')
add('U53','TPS3700DDCR',sot+'TSOT-23-6',(3.1,3.1,1.1),6,'pack NTC window comparator')
add('U48 U50','TPS22918DBVR',sot+'SOT-23-6',(3.1,3.1,1.45),6,'3V3 load switch')
add('U52','TPS3808G33DBVR',sot+'SOT-23-6',(3.1,3.1,1.45),6,'management reset',90)
add('U54','SN74LVC2G00DCUR',ti+'DCU0008A',(3.4,2.4,.9),8,'dual NAND interlock, arbitration incomplete')
for ref,role in [('U15','LPDDR auxiliary'),('U31','3V3 boot'),('U33','memory IO'),('U34','0V75'),
                 ('U35','1V8 only, separate 3V3 required'),('U36','VDD2'),('U49','retimer 0V9')]:
    add(ref,'TPS62867RQYR',ti+'RQY0009A',(1.6,2.6,1),9,role+' / low voltage buck')
add('U37','TPS62870Z0WRXSR',ti+'RXS0016A',(2.65,3.65,1.05),17,'VDDQ / settings and startup TBD')
for i,rail in enumerate(['VDD']*3+['SOC']*2+['SR'],1):
    add('QP'+str(i),'CSD95490Q5MC',ti+'CSD95490Q5MC',(5.1,6.1,1.05),13,
        'VDDCR_'+rail+' / 12V PWM stage, U4 compatibility TBD',0 if i<=3 else 180)
for ref,part,role in [('QB1','NVMFS6H858NLT1G','high'),('QB2','NVMFS6H848NLT1G','low')]:
    add(ref,part,'Package_SO/ONSemi_SO-8FL_488AA',(5.3,6.3,1.1),5,'12V '+role+' side, Vgs pending',270)
add('RS1','Vishay WSLP2512 5mOhm 1%','SM128_Vishay/WSLP2512_R005',(6.35,3.18,.89),2,'12V 5mOhm sense trial')
add('F1','Littelfuse 0451005.MRL','Fuse/Fuse_Littelfuse-NANO2-451_453',(6.35,2.8,2.8),2,'charge fuse / interrupt and rating TBD')
add('D3','Vishay SMAJ54A-E3/61','Diode_SMD/D_SMA',(5.3,2.8,2.4),2,'EPR TVS / clamp unqualified')
add('Q41','CSD19538Q3A',ti+'DNH0008A',(3.4,3.4,.9),5,'reverse block / common drain 5')
add('Q42','NTS4172NT1G','SM128_Onsemi/NTS4172N_CASE419',(2.4,2.2,1.0),3,'CE sink candidate / permission unconnected')
add('Q43','PMF250XNE',sot+'SOT-323_SC-70',(2.4,2.15,1.1),3,'logic MOSFET / drive TBD')

# Preserve the P1 routed island. Move only unassigned parts.
moves={
    'J5':(-48,-37.65),'U26':(-42.85,-21.8),'U31':(-53.25,-13.7),
    'U32':(-53.45,-26.1),'L8':(-53.4,-8.75),'U39':(-38.05,-5.3),
    'U14':(-43.75,-4.9),'L6':(-48.5,-5),'L15':(-37.7,.1),'C421':(-29.55,3.3),
    'C409':(-38.1,-8.6),'C410':(-34.7,-8.6),'Q42':(-40.5,22.65),
    'Q43':(-38.05,-5.3),'U52':(-6.22,36.35),'U47':(-31,24.4),
    'QB1':(48.95,19.45),'QB2':(48.6,26.65),'RS1':(48.4,32.55),
    'C89':(42.2,31.05),'U49':(43.4,35.15),'U48':(39.4,34.8),
    'F1':(-19.1,25.85),'U37':(-4.15,25.7),'D3':(-45.1,48),
}
for j in range(4):
    moves[f'C{424+j}']=(53.65,16.6+j*4.68)
for i in range(4,7):
    # Left stages and the two banks of rear local capacitors track their inductors.
    moves[f'QP{i}']=(-31.18,(-20,-11,-2)[i-4])
    moves[f'LP{i}']=(-25.1,(-20,-11,-2)[i-4])
    for j in range(3):
        moves[f'C{300+3*(i-1)+j}']=(-31.18,moves[f'QP{i}'][1]+(2.1,0,-2.1)[j])

def apply(ref,val,x,y,w,d,h,kind,lib,rot):
    x,y=moves.get(ref,(x,y))
    if ref in trials:
        assert not lib,ref
        t=trials[ref]
        val=t.role+' / '+t.mpn+' / P2 trial'
        lib=t.pattern
        rot=t.rotation
        w,d,h=t.size
        if ref in ('RS1','F1'):
            kind='res'
        if ref=='D3':
            kind='metal'
    if ref in ('C424','C425','C426','C427'):
        w,d,rot=d,w,90
    return val,x,y,w,d,h,kind,lib,rot


def review(root,items):
    """List every original P1 placeholder, including the unresolved ones."""
    import csv
    import re
    pending={
        'J3':'USB4210 推荐板厚 1.20 mm，与主板 1.60 mm 不同',
        'J4':'Witarea 旗形口所需板边距现有轮廓约 2.1 mm，固定脚悬空风险',
        'J7':'JAE WP12 缺 SJ131128 推荐焊盘及导电加强脚核验',
        'U1':'HX470 FP8 缺匹配球位表和装配方向图',
        'U4':'MP2825 控制器完整封装、SVI 及与功率级的接口未确认',
        'U8':'PS8835 缺焊盘图和准确球位表',
        'U26':'SM681Gx-Ax 缺对应后缀球位和装配图',
    }
    for i in range(21,25):
        pending['U'+str(i)]='缺 24 GB x32 对应堆叠版本的完整球位图'
    by_ref={i['ref']:i for i in items}
    assert {r for r,a in by_ref.items() if not a['pads']}==set(pending)
    with (root/'P2-changes.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        out=csv.writer(stream,lineterminator='\n')
        out.writerow(['位号','处理结果','候选料号或原占位描述','KiCad 封装','编号端子数（不含 MP）',
                      '板面','X (mm)','Y (mm)','角度 (deg)','用途或待补资料'])
        def order(r):
            k=re.fullmatch(r'([A-Z]+)([0-9]+)',r)
            return k[1],int(k[2])
        for ref in sorted(set(trials)|set(pending),key=order):
            a=by_ref[ref]
            t=trials.get(ref)
            out.writerow([ref,'CE局部实际连接，许可未接' if ref=='Q42' else '已放置候选焊盘，未接网' if t else '保留机械占位',
                          t.mpn if t else a['value'],a['pattern'],t.pins if t else 0,
                          a['side'],a['x'],a['y'],a['rot'],t.role if t else pending[ref]])
