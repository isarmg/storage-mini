"""Local converter-side input/output ceramic networks; not bulk capacitance qualification.
The large reservoir and independent input isolation remain mandatory prior to energizing.
"""
import pcbnew as p
SCHEME={
 'CHG_ACN':(('C35','2'),('C36','1'),('C223','2')),
 'CHG_SRP':(('C37','2'),('C38','2'),('C224','2')),
 'CHG_PGND':(('C35','1'),('C36','2'),('C37','1'),('C38','1'),('C223','1'),('C224','1')),
}
def paths(port,um):
 def pad(r,n):return um(port[(r,str(n))].GetPosition())
 return (
 ('ACN reservoir branch','CHG_ACN',p.F_Cu,.8,[(26.605,78.15),(26.605,77.78),pad('C36',1)]),
 ('ACN reservoir join','CHG_ACN',p.F_Cu,.8,[pad('C36',1),pad('C35',2)]),
 ('ACN local HF branch','CHG_ACN',p.F_Cu,.50,[(26.605,78.15),(28.7,78.15),pad('C223',2)]),
 ('SRP reservoir branch','CHG_SRP',p.F_Cu,.8,[(25.945,99.35),(25.945,100.1),(24.3,101.745),pad('C37',2)]),
 ('SRP reservoir join','CHG_SRP',p.F_Cu,.8,[pad('C37',2),pad('C38',2)]),
 ('SRP local HF branch','CHG_SRP',p.F_Cu,.50,[pad('C37',2),(25.0,101.745),pad('C224',2)]),
 )
def via_specs(port,um):
 return [('CHG_PGND',um(port[k].GetPosition()),.6,.3) for k in SCHEME['CHG_PGND']]
# Local branch under capacitor returns; avoid enlarging the switching-node zones.
PLANE=((25,80.8),(19.8,80.8),(19.8,75.5),(30.2,75.5),(30.2,82.5),(31.5,82.5),(31.5,80.5),(40.4,80.5),(40.4,83.4),(34.8,83.4),(34.8,96),(25.7,96),(25.7,96.4),(23.5,96.4),(23.5,100.0),(26.2,100.0),(26.2,105.1),(19.5,105.1),(19.5,94.55),(25.0,94.55))
