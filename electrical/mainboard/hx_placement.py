"""SM128 HX470 P1 placement only. Local coordinates in mm about the enclosure centre.
The reference FP8 supply architecture is documented in HX470.md. No ball or net inference.
"""
import csv


def envelope(root, pcb, ref, w, d, h, kind):
    """Reusable padless geometry. Never turn a provisional body into a PnP part."""
    folder = root/'SM128_Mechanical.pretty'
    folder.mkdir(exist_ok=True)
    name = f'{kind}_{w:g}x{d:g}x{h:g}_NO_PADS'
    lines = [f'(footprint "{name}" (version 20241229) (generator pcbnew) (layer "F.Cu")',
             '(descr "PROVISIONAL VOLUME ONLY - no electrical pads")',
             '(attr exclude_from_pos_files exclude_from_bom)']
    for layer,margin in [('F.Fab',0),('F.CrtYd',.1)]:
        a,b = w/2+margin,d/2+margin
        lines.append(f'(fp_rect (start {-a:g} {-b:g}) (end {a:g} {b:g}) '
                     f'(stroke (width 0.05) (type solid)) (fill none) (layer "{layer}"))')
    (folder/(name+'.kicad_mod')).write_text('\n'.join(lines+[')'])+'\n')
    f = pcb.FootprintLoad(str(folder),name)
    if not f:
        raise ValueError((ref,name))
    f.SetFPID(pcb.LIB_ID('SM128_Mechanical',name))
    return f


def inventory(root,items):
    fields = ['ref','side','x','y','rot','w','d','h','group','value','pattern','pads','placement']
    with (root/'placement-review.csv').open('w',encoding='utf-8-sig',newline='') as file:
        out = csv.DictWriter(file,fields,lineterminator='\n')
        out.writeheader()
        for a in sorted(items,key=lambda a:(a['side'],a['group'],a['ref'])):
            out.writerow(dict(a,placement='envelope only' if not a['pads'] else 'land present'))


def power_train(add):
    # Inductors face the APU. Driver blocks remain outside them on both flanks.
    for i in range(1,7):
        core = i<=3
        rail = 'VDDCR_VDD' if core else 'VDDCR_SOC' if i<6 else 'VDDCR_SR'
        y = (-21,-12,-3,-20,-11,-2)[i-1]
        qx,lx = (28.25,22) if core else (-30.35,-25.55)
        stage = 'MP86901-A' if i==6 else 'MP86941-D'
        add(f'QP{i}',f'{rail} / {stage} family space only',qx,y,3,3 if i==6 else 5,1.25,group='CPU_VRM')
        add(f'LP{i}',f'{rail} / XAL5030 size trial, current and L TBD',lx,y,5.3,5.5,3.1,
            'coil','Inductor_SMD/L_Coilcraft_XAL5030-XXX',group='CPU_VRM')
    add('U4','MP2825 class controller / AMD SVI pinout pending',36,-12,6,6,1.2,group='CPU_VRM')


def peripherals(add):
    # Values left open until the individual converters and loads are qualified.
    def chip(ref,val,x,y,w,d,h,group,lib=None,side='F'):
        add(ref,val,x,y,w,d,h,lib=lib,group=group,side=side)

    def passive(ref,val,x,y,group,code='0402',side='F',rot=0):
        sizes = {'0402':(1,.5,.55,'0402_1005Metric'),'0603':(1.6,.8,.95,'0603_1608Metric'),
                 '0805':(2,1.25,1.35,'0805_2012Metric'),'1206':(3.2,1.6,1.8,'1206_3216Metric')}
        w,d,h,s = sizes[code]
        resistor=ref.startswith('R')
        lib=('Resistor_SMD/R_' if resistor else 'Capacitor_SMD/C_')+s
        if rot%180:
            w,d=d,w
        add(ref,val,x,y,w,d,.5 if resistor else h,'res' if resistor else 'cap',lib,
            group=group,side=side,rot=rot)

    def coil(ref,val,x,y,group):
        add(ref,val,x,y,4,4,2.1,'coil','Inductor_SMD/L_Coilcraft_XAL4020-XXX',group=group)

    # Local phase support behind the respective stages. Reserve space for sense returns.
    for i,y in enumerate((-21,-12,-3,-20,-11,-2),1):
        x = 28.25 if i<=3 else -30.35
        for n,(dy,role) in enumerate([(-2.1,'VIN ceramic'),(0,'VCC bypass'),(2.1,'BOOT capacitor')]):
            passive(f'C{300+3*(i-1)+n}',f'QP{i} {role} / TBD',x,y+dy,'PHASE_BYPASS',
                    '0603' if not n else '0402','B')
        for n in range(2):
            passive(f'C{320+2*(i-1)+n}',f'LP{i} output ceramic / TBD',22.7 if i<=3 else -25.3,
                    y+(-1 if n==0 else 1),'PHASE_BYPASS','0603','B')
    for n in range(4):
        passive(f'C{332+n}','U4 local rail bypass / TBD',32.7+n*2.25,-16.6,'CPU_VRM')
    # 12 V protected branches and management. Keep inside the two connector groups.
    for i,(x,y,sign) in enumerate([(-39,-37.7,-1),(39,-32,1)]):
        group='TRAY_A' if not i else 'TRAY_B'
        chip(f'U{27+i}','Tray 12V protection / current-rated switch TBD',x,y,4,4,1.2,group)
        chip(f'U{29+i}','Board ID and reset gating / logic TBD',-36 if i==0 else 36,
             -39.5 if i else -39.8,3.2,2.5,1,group,side='B')
        for j in range(2):
            passive(f'C{340+2*i+j}','Tray 12V bypass / TBD',x+sign*(1.5+j*3.25),y+4.05 if i else y-3.9,
                    group,'0603','B')
        for j in range(3):
            passive(f'R{301+3*i+j}',('ID sense','enable default off','reset bias')[j]+' / TBD',
                    sign*(33+2*j),-36.3,group,'0402','B')
        for j in range(2):
            passive(f'C{344+2*i+j}','Clock buffer bypass / TBD',sign*(27.5+j*3),-33,group,'0402','B')
    # Boot SSD support, terminating the mechanical gap outside the BGA footprint.
    chip('U31','Boot SSD 3V3 point of load / TBD',-52.5,-21,3,3,1.1,'BOOT_PWR')
    coil('L8','Boot supply / L TBD',-52.4,-15.4,'BOOT_PWR')
    chip('U32','Boot reset gate / TBD',-52.4,-26.1,2.2,2.2,.95,'BOOT_PWR')
    for n in range(8):
        passive(f'C{350+n}','U26 bypass bank / TBD',-47+n%4*4,-28.7+13.8*(n//4),'BOOT_PWR','0603','B')
    for n in range(3):
        passive(f'C{358+n}','5V standby I/O bypass / TBD',-50+n*3.8,-5,'STBY_FILTER','0603','B')
    # DDR and auxiliary rails. These are spacing allocations, not a voltage prescription.
    for i,(x,y,role) in enumerate([(43,-21,'SoC memory I/O'),(43,-12,'0V75 auxiliary'),
                                  (43,-3,'1V8 and 3V3 auxiliary')]):
        chip(f'U{33+i}',role+' / converter TBD',x,y,4,4,1.1,'APU_AUX')
        coil(f'L{9+i}',role+' / L TBD',49,y,'APU_AUX')
        for j in range(2):
            passive(f'C{362+i*2+j}',role+' / bypass TBD',x+j*5,y+3.45,'APU_AUX','0603')
    for i,(x,rail) in enumerate([(-13,'VDD2'),(-4,'VDDQ')]):
        chip(f'U{36+i}',f'LPDDR5X {rail} regulator / TBD',x,25.7,3,3,1,'MEM_PWR')
        coil(f'L{12+i}',f'LPDDR5X {rail} / L TBD',x+4.3,(25.1 if i==0 else 25.7),'MEM_PWR')
    for i,x in enumerate((-27,-10.3,6.3,23)):
        for n,(dx,dy) in enumerate([(-4,-5),(0,-5),(4,-5),(-4,5),(0,5),(4,5)]):
            passive(f'C{370+6*i+n}',f'U{21+i} local LPDDR bypass / TBD',x+dx,13+dy,
                    'MEM_LOCAL','0402','B')
    # AON and drive bias, kept on the top face. D1/D2 are the isolated logic OR candidates.
    # Independent local AON converter; external protected source inputs not connected yet.
    for i,x in enumerate((-19.4,-11.65),1):
        add('D'+str(i),'STPS1H100A / isolated AON OR candidate',x,(29.50 if i==1 else 29.45),5.3,2.8,2.4,
            'metal','Diode_SMD/D_SMA',group='AON',rot=180 if i==1 else 0)
    add('U38','LM5165YDRCR / 3.3V AON COT',-16.0,33.30,3,3,1,'ic',
        'Package_SON/Texas_DRC0010J',group='AON',rot=90)
    add('L14','Coilcraft LPS6235-154MRC / 150uH 400V',-15.75,39.65,6.21,6.21,3.63,'coil',
        'SM128_Coilcraft/LPS6235',group='AON',rot=90)
    passive('C450','Murata GRM31CR72A105KA01L / 1uF 100V X7R AON input',-12.7,33.75,'AON','1206',rot=90)
    passive('C451','Murata GRM21BR660J226ME39K / 22uF 6.3V X7S AON output',-10.3,39.6,'AON','0805')
    passive('R450','0.50 ohm 5% / AON COT ripple ESR',-9,37.9,'AON',rot=180)
    passive('C452','33nF 10V X7R / AON soft-start',-18.9,34.0,'AON')
    passive('R451','121k 1% / AON COT frequency',-11.1,37.7,'AON')
    passive('R452','10k 1% / AON PGOOD pull-up',-9.7,33.1,'AON')
    passive('R453','24.9k 0.1% / AON ILIM 180mA preset',-21,32.65,'AON')
    chip('U39','LM5164 candidate / gated DRV_SUP',-36.5,-5.3,6.2,5,1.75,'DRIVER',
         'SM128_TI/TI_DDA0008B')
    coil('L15','Driver bias / L TBD',-33.1,2.25,'DRIVER')
    # Independent charger isolation. Reserve one eFuse option plus the reverse blocking FET.
    chip('U40','TPS26633RGER option / charger isolation',-29,46,4,4,1,'CHG_ISO',
         'Package_DFN_QFN/Texas_RGE0024H_VQFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm')
    chip('Q41','Charge-only reverse-block FET TBD',-34,45.5,3.5,3.5,1.15,'CHG_ISO')
    chip('D3','EPR surge clamp / TBD',-44.6,48,3.8,2.6,1.6,'EPR_FILTER')
    chip('F1','Charge branch fuse / TBD',-19.5,25.5,5,2.6,1.75,'CHG_ISO')
    # Backside supervision, over the cool logic area and away from the bridged switching nodes.
    sot='Package_TO_SOT_SMD/SOT-23-6'
    parts=[('U41','TPS3808G33DRVR supervisor / 3.07V',-24,29,2.2,2.2,.8,'SM128_TI/TI_DRV0006A'),
           ('U42','TPS3430 window watchdog',-18.5,29,3,3,1,'SM128_TI/TI_DRC0010R'),
           ('U43','SN74LVC1G74DCUR arm latch / VSSOP',-13,29,3.4,2.4,.9,'SM128_TI/TI_DCU0008A'),
           ('U55','SN74LVC2G17DCKR dual Schmitt conditioner',-15.5,23.8,2.4,2.15,1.1,'SM128_TI/TI_DCK0006A'),
           ('U44','SN74LVC1G11 permit gate A',-24,35,3.2,3,1.25,sot),
           ('U45','SN74LVC1G11 permit gate B',-19.25,35.2,3.2,3,1.25,sot),
           ('U46','SN74LVC1G11 final gate',-10.5,35,3.2,3,1.25,sot),
           ('U47','Independent DRV window monitor TBD',-31,24.5,3,3,1,None),
           ('Q42','CSD13380F3 CE sink / package TBD',-41.4,14.5,1.3,1.1,.65,None),
           ('Q43','Driver discharge switch TBD',-36.4,-5.3,2,2,.9,None)]
    for ref,val,x,y,w,d,h,lib in parts:
        chip(ref,val,x,y,w,d,h,'INTERLOCK',lib,'B')
    for i,(x,y) in enumerate([(-24,31.35),(-18.5,31.75),(-13,31.35),(-24,37.5),(-18.5,37.5),
                              (-13,37.5),(-31,27),(-16,39),(-10,41.6),(-37,-8.6),(-33,-8.6)]):
        passive(f'C{400+i}',('Murata GRM155R71C104KA88D / 100nF X7R 16V supervisor and latch bypass' if i in (0,2) else 'Local AON / monitoring bypass TBD'),x,y,'INTERLOCK',
                '0603' if i>6 else '0402','B')
    for i,role in enumerate(('CE AON pull-up 10k 1%','CE gate default low 10k 1%','ARM default low','AON reset pull',
                             'WDO fault pull','PD valid default low','BMS permit default low','temperature default low',
                             'isolation default off','DRV default off','DRV upper divider','DRV lower divider',
                             'eFuse ILIM','eFuse UVLO','eFuse OVP','DRV discharge pull')):
        x,y = [(-46.2,22.8),(-43.6,22.8)][i] if i<2 else (-30.5+3*((i-2)%7),40.7+2*((i-2)//7))
        if i==2: x,y=-18.2,23.8
        if i==3: x,y=-27.5,30.5
        passive(f'R{310+i}',role+(' / 10k 1%' if i in (2,3) else ' / RC0402FR-0710KL candidate' if i in (0,1) else ' / unqualified'),x,y,'INTERLOCK','0402','B')
    passive('C453','Murata GRM155R71C104KA88D / 100nF X7R 16V Schmitt bypass',-12.8,23.8,'INTERLOCK','0402','B')
    passive('R454','10k 1% / armed output fail-low',-9.1,28.3,'INTERLOCK','0402','B')
    passive('R455','0 ohm reference test link / DEFAULT DNP',-38,20.5,'INTERLOCK','0402','B')
    # Input and converter-side bulk ceramic reserves. No capacity/voltage claim.
    for i,(x,y) in enumerate([(-43,1.6),(-38.25,1.6),(-32.5,24.5),(-27.6,24.2),
                              (48.5,24.65),(53.1,24.65),(48.5,27),(53.1,27)]):
        passive(f'C{420+i}',('Charger' if i<4 else '12V buck')+' bulk ceramic / TBD',x,y,'BULK','1206')
    chip('RS1','12V current shunt / size and resistance TBD',50,30.5,5.2,3,1.1,'BUCK_SENSE')
    # USB4 power domains and ESD, boot/control support and board telemetry.
    chip('U48','Retimer 3V3 load switch TBD',40,34,3,3,1,'USB_AUX')
    chip('U49','Retimer 0V9 supply TBD',45,34,3,3,1,'USB_AUX')
    chip('U50','Right PD 3V3 switch TBD',24,43,3,3,1,'USB_AUX')
    chip('U51','USB4 second ESD bank TBD',33,47.5,2.2,2.2,.65,'USB_AUX')
    chip('U52','EC supply and reset supervisor TBD',-6.1,36.5,2.4,2.4,1,'CONTROL')
    chip('U53','Temperature monitor / pack NTC interface TBD',-22,47,3,3,1,'INTERLOCK',side='B')
    chip('U54','Dual input hardware arbitration TBD',2,46,4,4,1,'INTERLOCK',side='B')
    for i,(x,y) in enumerate([(35,39),(39,39),(42,39),(29,34),(33,34),(46,45),
                              (0,31),(4,32),(22,34),(25,34),(15,32),(-4,36),(9,34),(9,39)]):
        passive(f'C{430+i}','USB supply bypass TBD' if i<6 else 'Logic bypass TBD',x,y,
                'USB_LOCAL' if i<6 else 'CONTROL','0402','B')
    for i,(x,y) in enumerate([(15,35),(18,35),(21,38),(24,38),(0,39),(4,39),(16,30),(20,30)]):
        passive(f'R{330+i}','EC / SPI / PD bias TBD',x,y,'CONTROL','0402','B')
