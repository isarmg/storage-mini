"""Coilcraft XGL6020-681MEC nominal DNP land+body. No buck pin map/routing."""
import lands as L
NAME='XGL6020_681MEC_DNP'
def lands():
 pads=[L.smd(i,s*2.02,0,1.43,5.50,paste=False) for i,s in enumerate((-1,1),1)]
 models=[L.box(0,0,1.05,6.51,6.71,2.1,(.29,.32,.35))]
 models += [L.box(s*2.02,0,.08,1.25,5,.16,L.METAL) for s in(-1,1)]
 L.save(NAME,(0,0,6.71,6.91),pads,models,'Coilcraft XGL6020-681MEC original recommended land pattern; H2.1 max; DNP no paste/net')
