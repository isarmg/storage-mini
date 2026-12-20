"""Source-backed unrouted front-side placement study for power and board control."""
# The MEC1723 /SZ ball names come from DS00003583F Table 2-1; physical
# hole pattern is not a filled 13x13 grid.  Figure 1-5 of AN3759 supplies
# 0.25 mm copper land, 0.35 mm mask opening and 0.65 mm pitch.
EC_ROWS={
    'A': '1 2 3 4 5 6 7 8 9 10 11 12 13',
    'B': '1 2 3 4 5 6 7 8 9 10 11 12 13',
    'C': '1 2 3 4 5 6 7 8 9 10 11 12 13',
    'D': '1 2 3 11 12 13',
    'E': '1 2 3 5 6 7 8 9 11 12 13',
    'F': '1 2 3 5 6 7 8 9 11 12 13',
    'G': '1 2 3 5 6 8 9 11 12 13',
    'H': '1 2 3 5 6 7 8 9 11 12 13',
    'J': '1 2 3 5 6 7 8 9 11 12 13',
    'K': '1 2 3 11 12 13',
    'L': '1 2 3 4 5 6 7 8 9 10 11 12 13',
    'M': '1 2 3 4 5 6 7 8 9 10 11 12 13',
    'N': '1 2 3 4 5 6 7 8 9 10 11 12 13',
}
def place_power_control(board, put, fp_base, pad, qfn, rgy, get_std, p):
    ec=fp_base(board,'MEC1723_WFBGA_SZ',(9,9))
    all_balls=set()
    for row,(letter,values) in enumerate(EC_ROWS.items()):
        for n in map(int,values.split()):
            ball=f'{letter}{n}'
            q=pad(ec,ball,(n-7)*.65,(row-6)*.65,.25,.25)
            q.SetShape(p.PAD_SHAPE_CIRCLE)
            q.SetLocalSolderMaskMargin(p.FromMM(.05))
            all_balls.add(ball)
    assert len(all_balls)==144 and 'G7' not in all_balls and {'A1','N13','E5'}<=all_balls
    put(ec,'U501','MEC1723N-B0-I/SZ',54,74,'EC candidate; physical balls only','MEC1723_WFBGA_SZ',(9,9))
    put(qfn(board,'TI_RSL0048G',6,6,12,12,.4,2.875,2.875,.55,.2,4.2,4.2),'U502','CDCDB800RSLR',72,57,
        'PCIe Gen5 clock fanout candidate, 8 outputs','TI_RSL0048G',(6,6))
    for ref,val,x,y,fp,mdl,body,why in [
        ('U503','W25Q16JVSSIQ',52,59,'SOIC-8_5.3x5.3mm_P1.27mm','SOIC-wide',(5.3,5.3),'separate EC flash candidate; voltage and firmware to validate'),
        ('U504','W25Q256JW 208mil',58,45,'SOIC-8_5.3x5.3mm_P1.27mm','SOIC-wide',(5.3,5.3),'host SPI flash candidate; image capacity and chip-select to validate'),
        ('U505','CAT24C512WI-GT3',120,33,'SOIC-8_3.9x4.9mm_P1.27mm','SOIC-narrow',(3.9,4.9),'EPR PD configuration EEPROM from PMP41115; image to validate'),
    ]:
        put(get_std('Package_SO',fp),ref,val,x,y,why,mdl,body)
    put(rgy(board),'U701','LM5148RGYR',91,48,'20 V to 12 V SSD buck candidate; not a current-rated design','TI_RGY0024F',(3.5,5.5))
    for ref,x,y,why in [
        ('Q601',130,60,'charger reference leg 1 high'),('Q602',138.5,60,'charger reference leg 1 low'),
        ('Q603',130,68,'charger reference leg 2 high'),('Q604',138.5,68,'charger reference leg 2 low'),
        ('Q611',128,98,'48 V to 20 V buck high candidate'),('Q612',137,98,'48 V to 20 V buck low candidate'),
        ('Q701',87,57,'20 V to 12 V buck high candidate'),('Q702',96,57,'20 V to 12 V buck low candidate'),
    ]:
        put(get_std('Package_SO','PowerPAK_SO-8_Single'),ref,'SiR880BDP-T1-RE3',x,y,why,'PowerPAK-SO8',(6.15,5.15))
    for ref,x,y,why in [('L601',130.5,79,'BQ25756 reference choke per PMP41115; height keepout study'),
                        ('L611',129.5,111,'48 V to 20 V choke size allowance; inductance not selected'),
                        ('L701',79,43,'20 V to 12 V choke size allowance; inductance not selected')]:
        b=(13.45,12.8)
        val='CMLB135T-100MS candidate' if ref=='L601' else 'Power inductor envelope'
        put(fp_base(board,'Choke-reserve',b,True),ref,val,x,y,why,'Choke-reserve',b)
    for ref,x,y,why in [('R601',140,43,'PMP41115 charger input current sense'),('R602',134.5,49,'PMP41115 charger output current sense')]:
        put(get_std('Resistor_SMD','R_2512_6332Metric'),ref,'WSL25125L000FEA',x,y,why,'R2512',(6.3,3.2))
    for ref,val,x,y,body,mdl in [
        ('U506','TPSM365R6RDNR',46,39,(3.5,4.5),'RDN-reserve'),
        ('J601','Battery power + monitored harness',132,128,(10,5),'BAT-harness-reserve'),
        ('REG_CPU','CPU regulator controller / stages',55,95,(12,10),'VRM-reserve'),
        ('REG_MEM','Memory regulator controller / stages',100,127,(12,10),'VRM-reserve'),
    ]:
        put(fp_base(board,mdl,body,True),ref,val,x,y,'package or connector reserve, no released footprint',mdl,body)
    for i,(x,y) in enumerate([(48,67),(51,67),(55,67),(59,67),(48,80),(52,81),(56,81),(60,80),(61,75)]):
        val='1uF low ESR' if i==8 else '100nF EC decoupling'
        put(get_std('Capacitor_SMD','C_0603_1608Metric'),f'C{510+i}',val,x,y,'MEC172x AN3759 Fig. 1-2 passive candidate','C0603',(1.6,.8))
    for i,(x,y) in enumerate([(68,52),(73,52),(77,52),(68,62),(73,62),(77,62)]):
        put(get_std('Capacitor_SMD','C_0603_1608Metric'),f'C{530+i}','Clock decoupling position',x,y,
            'clock supply bypass candidate; value/rails await schematic','C0603',(1.6,.8))
