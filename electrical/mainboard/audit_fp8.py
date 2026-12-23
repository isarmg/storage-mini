"""Optional, uses OpenCV and NumPy. Original image URLs and limitations in P5.md."""
import numpy as np
import cv2 as cv
import hashlib,csv
from pathlib import Path
import p5_parts
# filename argument, sha256, ROI (x0 y0 x1 y1), filter diameter, response
SOURCES=[
  ('NBZip','2e782abd5cdd9673b47afbb09e4bdf781ec15d9ed497c33305bafc7c1d183ca4',(80,85,1200,780),16,10),
  ('XZZ','fac8f136a7494caac1f230e12e709064117a83ad6ae61502fc7aa4c49f28e0a2',(365,785,732,1015),5,10)
]


def detect(source,raw):
    name,sha,rect,d,limit=source
    if hashlib.sha256(raw).hexdigest()!=sha:
        raise ValueError('Different reference image for '+name)
    im=cv.imdecode(np.frombuffer(raw,np.uint8),0).astype(np.float32)
    dog=cv.GaussianBlur(im,(0,0),d*.43)-cv.GaussianBlur(im,(0,0),d*.175)
    mx=(cv.dilate(dog,np.ones((d//2*2+1,)*2))==dog)&(dog>=limit)
    y,x=np.where(mx)
    keep=(y>0)&(x>0)&(y+1<len(im))&(x+1<im.shape[1])
    x,y=x[keep],y[keep]
    def offset(dx,dy):
        a,b,c=(dog[y+dy*i,x+dx*i] for i in (-1,0,1))
        return (a-c)*.5/(a+c-2*b-1e-6)
    z=np.stack([x+offset(1,0),y+offset(0,1),dog[y,x]],axis=1)
    return crop(source,z)


def crop(source,z):
    x,y,u,v=source[2]
    return z[(z[:,0]>x)&(z[:,0]<u)&(z[:,1]>y)&(z[:,1]<v)&(z[:,2]>=source[4]),:2]


def map_points(source,points):
    # Fit only the five outer landmarks per corner. The other positions
    # are reserved for validation, including the centre and staggered rows.
    if len(points)!=1270:
        raise ValueError(f'{source[0]}: {len(points)} detected centres')
    pitch=source[3]*1.8
    fr=[]; to=[]
    for sx,sy in ((-1,-1),(1,-1),(-1,1),(1,1)):
        group=points[np.argsort(-points@[sx,sy])[:5]]
        centre=group.mean(0)
        for i,j in [(0,1),(1,0),(0,2),(2,0),(1,1)]:
            approx=centre+[sx*(.8-i)*pitch,sy*(.8-j)*pitch]
            fr.append(group[np.argmin(np.linalg.norm(group-approx,axis=1))])
            to.append([sx*(18.8-i),sy*(11.3-j)])
    assert len(np.unique(fr,axis=0))==20
    H=cv.findHomography(np.asarray(fr),np.asarray(to),method=0)[0]
    norm=cv.perspectiveTransform(points[:,None,:].astype('float64'),H)[:,0,:]
    T=np.array([p[1:] for p in p5_parts.geometry()])
    distances=np.linalg.norm(T[:,None,:]-norm[None,:,:],axis=2)
    ids=distances.argmin(1)
    residual=distances.min(1)
    print(source[0],len(np.unique(ids)),np.percentile(residual,[50,95,100]).round(5))
    assert len(np.unique(ids))==len(points) and residual.max()<.25
    return np.column_stack((points[ids],norm[ids],residual))

def write_report(path,a,b):
    with Path(path).open('w',encoding='utf-8-sig',newline='') as stream:
        out=csv.writer(stream,lineterminator='\n')
        out.writerow(['trial_id','x_mm','y_mm']+
                     [source[0]+'_'+v for source in SOURCES
                      for v in ['px','py','fit_x_mm','fit_y_mm','residual_mm']])
        for row,pa,pb in zip(p5_parts.geometry(),a,b):
            out.writerow([*row,*[f'{v:.6f}' for v in (*pa,*pb)]])


if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description='Check both original stencil images locally (no network).')
    ap.add_argument('nbzip',type=Path)
    ap.add_argument('xzz',type=Path)
    ap.add_argument('output_csv',type=Path)
    args=ap.parse_args()
    observations=[map_points(s,detect(s,p.read_bytes()))
                  for s,p in zip(SOURCES,(args.nbzip,args.xzz))]
    write_report(args.output_csv,*observations)
