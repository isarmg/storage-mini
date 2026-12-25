"""Actual STEP B-Rep tessellation render. No generated imagery or fabricated component geometry."""
from pathlib import Path
import argparse, numpy as np, cadquery as cq
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image

def parts(path):
    a=cq.Assembly.importStep(str(path));out=[]
    for n,o in a.objects.items():
        if o.obj is None:continue
        v,t=o.obj.moved(o.loc).tessellate(.15,.20)
        if not t:continue
        # Assembly names may include full prefixes; actual source color from STEP.
        c=o.color.toTuple()[:3] if o.color else (.64,.68,.74)
        if 'FAN_9GA_FRAME' in n:c=(.23,.27,.30) if not n.endswith('_3') else (.29,.33,.37)
        if 'QX19_SUCTION_DRAWING' in n:c=(.82,.18,.13)
        elif 'QX19_BODY' in n:c=(.92,.52,.16)
        out.append((n,np.array([(q.x,q.y,q.z) for q in v]),np.asarray(t),np.asarray(c)))
    return out
def render(p,az,el,omit=(),scale=4.35,origin=(100,100,47),w=1220,h=1000):
    im=np.full((h,w,3),[242,245,248],dtype=np.uint8);depth=np.full((h,w),-1e9,dtype=np.float32)
    e,a=np.deg2rad([el,az]);cam=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)])
    rt=np.array([-np.sin(a),np.cos(a),0.]);up=np.cross(cam,rt);basis=np.stack([rt,up,cam],axis=1)
    for n,v,idx,c in p:
        if any(k in n for k in omit):continue
        q=(v-np.asarray(origin))@basis;q[:,0]=q[:,0]*scale+w/2;q[:,1]=h/2-q[:,1]*scale
        for ids in idx:
            xyz=q[ids];a,b,d=xyz
            x0=max(0,int(np.floor(xyz[:,0].min())));x1=min(w-1,int(np.ceil(xyz[:,0].max())))
            y0=max(0,int(np.floor(xyz[:,1].min())));y1=min(h-1,int(np.ceil(xyz[:,1].max())))
            if x1<x0 or y1<y0:continue
            det=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])
            if abs(det)<1e-8:continue
            yy,xx=np.ogrid[y0:y1+1,x0:x1+1];xx=xx+.5-a[0];yy=yy+.5-a[1]
            t=((d[1]-a[1])*xx-(d[0]-a[0])*yy)/det;u=(-(b[1]-a[1])*xx+(b[0]-a[0])*yy)/det
            z=a[2]+t*(b[2]-a[2])+u*(d[2]-a[2]);dep=depth[y0:y1+1,x0:x1+1]
            ok=(t>=-1e-5)&(u>=-1e-5)&(t+u<=1.00001)&(z>dep)
            if not ok.any():continue
            nrm=np.cross(v[ids[1]]-v[ids[0]],v[ids[2]]-v[ids[0]]);ln=np.linalg.norm(nrm)
            if ln<1e-10:continue
            lighting=.56+.44*abs(nrm@np.array([.4,-.48,.78])/ln)
            col=np.asarray(np.clip(c*lighting*255,0,255),dtype=np.uint8)
            dep[ok]=z[ok];im[y0:y1+1,x0:x1+1][ok]=col
    return Image.fromarray(im)
def main(path,out):
    a=parts(path)
    for n,az,el,omit,scale,org in [('closed',-40,30,(),4.15,(100,100,49)),('top',-90,90,(),4.1,(100,100,50)),('lid-off',-40,42,('LIFT_OFF','TOP_SSD_CONTACT'),3.82,(100,100,50)),('layout-top',-90,90,('LIFT_OFF','TOP_SSD_CONTACT','PSU_DEFLECTOR_ROOF','FULL_WIDTH_TOP_SHROUD'),4.1,(100,100,50)),('right',0,0,(),4.4,(100,100,50)),('fan-intake',150,33,('CASE_G4','LIFT_OFF','TOP_SSD_CONTACT','PSU_DEFLECTOR_ROOF','FULL_WIDTH_TOP_SHROUD'),3.72,(100,100,48)),('bottom',-90,-90,(),4.1,(100,100,50))]:
        render(a,az,el,omit,scale,org).save(out/f'dock-g4-{n}.png')
    bank=[x for x in a if any(k in x[0] for k in ('FAN_9GA_FRAME','COPPER_FIN','TUBE_VISUAL'))]
    if bank:render(bank,180,15,(),4.6,(155,100,65),w=1220,h=700).save(out/'dock-g4-fan-bank.png')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('step',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True);main(a.step,a.out)
