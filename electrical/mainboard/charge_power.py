"""U5 switch bank: physically shared drain, source bars, pre/post sense shunts and L4.
Phase 1 is DC connectivity / copper geometry; not a qualified power stage.
No gate drive, input isolation, high frequency decoupling bank, external DRV_SUP or BMS enable.
"""
import pcbnew as p

# U5 Figure 7-18, left buck bridge and right boost bridge: high-side source
# joins low-side drain and respective L4 end. The high-side drain connects
# to the converter-side shunt pad (ACN after RAC, SRP before RBAT).
# QC3 high-side is below QC4 low-side, both rotated 270 degrees.
S=lambda r: tuple((r,str(i)) for i in (1,2,3))
SCHEME={
 'CHG_SW1':S('QC1')+(('QC2','5'),('L4','1')),
 'CHG_SW2':S('QC3')+(('QC4','5'),('L4','2')),
 'CHG_ACN':(('QC1','5'),),
 'CHG_SRP':(('QC3','5'),),
 'CHG_PGND':S('QC2')+S('QC4'),
}
# Through vias in power lands must be filled and capped; no open via-in-pad.
SW1_BANK=((21.2,90.05),(22.2,90.05),(23.2,90.05),(21.2,91.05),(22.2,91.05),(23.2,91.05))
SW1_L=((27.635,101.3),(28.835,101.3),(27.635,102.3),(28.835,102.3))
SW2_BANK=((37.2,85.7),(38.2,85.7),(39.2,85.7),(37.2,86.7),(38.2,86.7),(39.2,86.7))
SW2_L=((36.585,101.3),(37.785,101.3),(36.585,102.3),(37.785,102.3))
PGND_VIAS=((21.85,96.0),(22.6,96.0),(23.35,96.0),(37.165,81.15),(38.435,81.15),(39.705,81.15))
SRP_BANK=((36.9,92.25),(37.9,92.25),(38.9,92.25),(36.9,93.25),(37.9,93.25),(38.9,93.25))
SRP_R=((25.25,99.0),(25.95,99.0),(26.65,99.0))
SW1_SENSE=(32.35,86.10)
SW2_SENSE=(33.25,93.13)
VIAS={'CHG_SW1':SW1_BANK+SW1_L+(SW1_SENSE,), 'CHG_SW2':SW2_BANK+SW2_L+(SW2_SENSE,), 'CHG_PGND':PGND_VIAS, 'CHG_SRP':SRP_BANK+SRP_R}
# Keep original controller ground plane; add two connected branches at the
# low-side source return banks. Keep switching nodes from forming large polygons.
PLANE=((25.0,82.5),(31.5,82.5),(31.5,80.5),(40.4,80.5),(40.4,83.4),(34.8,83.4),(34.8,96.0),(25.7,96.0),(25.7,96.4),(19.5,96.4),(19.5,94.55),(25.0,94.55))

def paths(port,um):
    def pad(r,n):return um(port[(r,str(n))].GetPosition())
    result=[]
    def path(name,net,layer,width,pts):
        result.append((name,net,layer,width,pts))
    def bar(ref,net,y):
        xs=[]
        for i in (1,2,3):
            a=pad(ref,i);b=(a[0],y);xs.append(b)
            path(ref+' source '+str(i),net,p.F_Cu,.55,[a,b])
        path(ref+' source bar',net,p.F_Cu,.65,sorted(xs))
    bar('QC1','CHG_SW1',87.95);bar('QC2','CHG_PGND',95.25)
    bar('QC3','CHG_SW2',88.45);bar('QC4','CHG_PGND',81.15)
    for k,xy in enumerate(PGND_VIAS[:3]):path('QC2 PGND fan '+str(k),'CHG_PGND',p.F_Cu,.65,[(21.565,95.25),(xy[0],95.7),xy])
    # No copper underneath isolated gate terminal on the package side.
    path('SW1 bridge strap','CHG_SW1',p.F_Cu,1.15,[(21.565,87.95),(21.565,89.0),(22.2,89.635),(22.2,90.05)])
    path('SW2 bridge strap','CHG_SW2',p.F_Cu,1.15,[(38.435,88.45),(38.435,87.735),(38.2,87.5),(38.2,86.7)])
    # Physical converter-side input shunt, enter landing perimeter rather than Kelvin center.
    path('ACN power feed','CHG_ACN',p.F_Cu,1.5,[(26.605,80.25),(24.25,80.25),(22.2,82.3),(22.2,83.8642)])
    # Multiple filled/capped vias share current with the inner route. These pads
    # are common drain copper; each via is wholly inside a land or trace.
    for net,bank,center in [('CHG_SW1',SW1_BANK,(22.2,90.55)),('CHG_SW2',SW2_BANK,(38.2,86.2)),('CHG_SRP',SRP_BANK,(37.9,92.75)),('CHG_SRP',SRP_R,(25.95,99.0))]:
        for k,v in enumerate(bank):path(net+' bank '+str(k)+str(center),net,p.In3_Cu if net!='CHG_SRP' else p.In4_Cu,1.0,[v,center])
    for net,bank,center in [('CHG_SW1',SW1_L,(28.235,101.8)),('CHG_SW2',SW2_L,(37.185,101.8))]:
        for k,v in enumerate(bank):path(net+' L4 via '+str(k),net,p.In3_Cu,1.0,[v,center])
    path('SW1 inductor power','CHG_SW1',p.In3_Cu,1.6,[(22.2,90.55),(22.2,91.2),(23.8,92.8),(23.8,94.6),(25.8,96.6),(27.6,96.6),(28.235,97.235),(28.235,101.8)])
    path('SW2 inductor power','CHG_SW2',p.In3_Cu,1.6,[(38.2,86.2),(39.1,86.2),(40.35,87.45),(40.35,98.635),(37.185,101.8)])
    path('SRP battery power','CHG_SRP',p.In4_Cu,1.6,[(37.9,92.75),(37.9,94.3),(35.6,96.6),(28.35,96.6),(25.95,99.0)])
    # Take switch reference back to the existing local bootstrap caps. This is
    # the reference route; must be paired and requalified with gate escape.
    path('SW1 sense top','CHG_SW1',p.F_Cu,.22,[pad('C211',2),SW1_SENSE])
    path('SW1 sense inner','CHG_SW1',p.In5_Cu,.50,[SW1_SENSE,(31.45,87.0),(27.8,87.0),(27.55,87.25),(25.85,87.25),(25.35,86.75),(24.65,86.75),(23.2,88.2),(23.2,90.05)])
    path('SW2 sense top','CHG_SW2',p.F_Cu,.22,[pad('C214',1),SW2_SENSE])
    path('SW2 sense inner','CHG_SW2',p.In5_Cu,.50,[SW2_SENSE,(35.0,93.13),(35.8,92.33),(35.8,88.5),(37.2,86.7)])
    return tuple(result)
