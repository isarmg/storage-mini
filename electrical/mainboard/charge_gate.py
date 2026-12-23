"""BQ25756 gate-drive escape, local bias/bootstrap loops and source returns.
The four narrow QFN escapes terminate at 0.50/0.30 mm through vias.
The main gate and return corridors are 0.508 mm; high-side drive and SW
reference occupy adjacent In6/In5, low-side drive and PGND In8/In7.
These are layout candidates, not qualified switch-loop inductance or EMI.
All via-in-pad sites require filled/capped construction; no power-on release.
"""
import pcbnew as p
SCHEME={ 'CHG_HIDRV1':(('U5','27'),('QC1','4')), 'CHG_LODRV1':(('U5','25'),('QC2','4')), 'CHG_HIDRV2':(('U5','19'),('QC3','4')), 'CHG_LODRV2':(('U5','21'),('QC4','4')) }
def geometry(port,um):
 def pos(r,n):return um(port[(r,str(n))].GetPosition())
 paths=[];vias=[]
 def path(name,n,l,w,ps):paths.append((name,n,l,w,ps))
 def via(n,xy,w=.6,d=.3):vias.append((n,xy,w,d))
 F=p.F_Cu
 H1=(32.05,87.78);L1=(32.7,88.85);L2=(32.6,90.85);H2=(32.15,92.1)
 S1=(32.0,86.7);S2=(32.25,94.35)
 for n,xy,pin in [('CHG_HIDRV1',H1,27),('CHG_LODRV1',L1,25),('CHG_LODRV2',L2,21),('CHG_HIDRV2',H2,19)]:
  via(n,xy,.5,.3);a=pos('U5',pin);path(n+' escape',n,F,.2,[a,(31.75,a[1]),xy])
 for n,x in [('CHG_SW1',S1),('CHG_SW2',S2)]:via(n,x)
 path('SW1 local','CHG_SW1',F,.2,[pos('U5',28),(31.7,87.3),(31.95,87.05),S1,(32.0,85.45),pos('C211',2)])
 path('BTST1 local','CHG_BTST1',F,.2,[pos('U5',26),(31.75,88.3),(32.05,88.4),(32.55,88.15),(32.95,88.0),(32.95,86.5),pos('C211',1)])
 path('REGN local','CHG_REGN',F,.20,[pos('U5',24),(31.75,89.3),(32.5,89.5),(33.2,89.5),pos('C212',1)])
 path('REGN return','CHG_PGND',F,.25,[pos('C212',2),(34.55,87.575)])
 via('CHG_PGND',(34.55,87.575))
 via('CHG_REGN',pos('C212',1))
 path('DRV_SUP local','CHG_DRV_SUP',F,.20,[pos('U5',23),(31.75,89.8),(32.15,90.2),(33.2,90.2),pos('C213',2)])
 path('DRV_SUP return','CHG_PGND',F,.25,[pos('C213',1),(34.55,92.235)])
 via('CHG_PGND',(34.55,92.235))
 path('BTST2 local','CHG_BTST2',F,.20,[pos('U5',20),(32.05,91.3),(32.4,91.55),(32.95,91.55),(32.95,93.3),pos('C214',2)])
 path('SW2 local','CHG_SW2',F,.20,[pos('U5',18),(30.75,93.13),S2,pos('C214',1)])
 gate1=pos('QC1',4);gate2=(24.67,91.73);gate3=pos('QC3',4);gate4=pos('QC4',4)
 for net,src in [('CHG_HIDRV1',gate1),('CHG_LODRV1',gate2),('CHG_HIDRV2',gate3),('CHG_LODRV2',gate4)]:via(net,src)
 path('LODRV1 FET escape','CHG_LODRV1',F,.508,[pos('QC2',4),(24.67,94.517),(24.67,92.0),gate2])
 for n,ref in [('CHG_SW1','QC1'),('CHG_SW2','QC3')]:via(n,pos(ref,3))
 path('HIDRV1 inner','CHG_HIDRV1',p.In6_Cu,0.508,[(32.05, 87.78), (29.35, 87.05), (24.6, 86.7), (24.105, 87.217)])
 path('SW1 source return','CHG_SW1',p.In5_Cu,0.508,[S1, (26.3, 86.85), (24.15, 86.4), (23.7, 86.45), (22.835, 87.217)])
 path('HIDRV2 inner','CHG_HIDRV2',p.In6_Cu,0.508,[(32.15, 92.1), (33.9, 90.85), (35.895, 89.183)])
 path('SW2 source return','CHG_SW2',p.In5_Cu,0.508,[S2, (34.4, 90.45), (36.35, 89.9), (37.165, 89.183)])
 path('LODRV1 inner','CHG_LODRV1',p.In8_Cu,0.508,[(32.7, 88.85), (26.9, 94.55), (25.95, 94.3), (24.65, 93.5), (24.67, 91.73)])
 path('LODRV2 inner','CHG_LODRV2',p.In8_Cu,0.508,[(32.6, 90.85), (34.7, 89.5), (35.5, 87.35), (35.895, 81.883)])
 via('CHG_PGND',(30.4,90.0))
 path('LODRV1 source return','CHG_PGND',p.In7_Cu,0.508,[(30.4,90.0),(30.0,91.5),(26.9,94.55),(25.95,94.3),(24.65,93.5),(24.65,94.6),(23.35,96.0)])
 path('LODRV2 source return','CHG_PGND',p.In7_Cu,0.508,[(34.55,92.235),(33.6,91.0),(34.7,89.5),(35.5,87.35),(36.15,82.8), (36.7, 82.2), (37.165, 81.15)])
 path('TS REGN feed','CHG_REGN',p.In2_Cu,0.2,[(33.8, 89.125), (32.5, 89.55), (29.9, 87.25), (28.0, 87.45), (25.7, 88.5)])
 return paths,vias
