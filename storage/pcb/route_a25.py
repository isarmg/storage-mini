"""Deterministic local grid search only for internal copper between explicit
land escapes. Every result is checked by KiCad DRC; no rules weakened.
"""
import heapq,math
import numpy as np
import pcbnew as p

def xy(v):return tuple(p.ToMM(t)-75 for t in v)
def segment_distance(X,Y,a,b):
    dx=b[0]-a[0];dy=b[1]-a[1];d=dx*dx+dy*dy
    if d<1e-18:return np.hypot(X-a[0],Y-a[1])
    z=np.clip(((X-a[0])*dx+(Y-a[1])*dy)/d,0,1)
    return np.hypot(X-(a[0]+z*dx),Y-(a[1]+z*dy))
def connect(B,name,a,b,width,layer,padspace=2.5):
    # All explicit constraints in millimeters. Leave 30um numerical margin
    # and additional diagonal half-cell sampling margin at raster resolution.
    step=.1;cl=.25
    lx=math.floor((min(a[0],b[0])-padspace)/step)
    ly=math.floor((min(a[1],b[1])-padspace)/step)
    hx=math.ceil((max(a[0],b[0])+padspace)/step)
    hy=math.ceil((max(a[1],b[1])+padspace)/step)
    xx=np.arange(lx,hx+1)*step;yy=np.arange(ly,hy+1)*step
    X,Y=np.meshgrid(xx,yy,indexing='ij')
    blocked=np.zeros(X.shape,dtype=bool)
    for c in B.b.GetTracks():
        if c.GetNetname()==name:continue
        if isinstance(c,p.PCB_VIA):
            q=xy(c.GetPosition());s=p.ToMM(c.GetWidth(layer))/2
            blocked|=np.hypot(X-q[0],Y-q[1])<s+width/2+cl
        elif c.GetLayer()==layer:
            blocked|=segment_distance(X,Y,xy(c.GetStart()),xy(c.GetEnd()))<p.ToMM(c.GetWidth())/2+width/2+cl
    for f in B.b.GetFootprints():
        for q in f.Pads():
            if q.GetNetname()==name or not q.IsOnLayer(layer):continue
            c=xy(q.GetPosition());r=max(p.ToMM(v) for v in q.GetSize())/2
            blocked|=np.hypot(X-c[0],Y-c[1])<r+width/2+cl
    # New traces must stay well inside 102 x36 G4 outline, local region away corners.
    blocked|=(X<-49.8)|(X>49.8)|(Y<-57.9)|(Y>-24.4)
    def index(q):return (round(q[0]/step)-lx,round(q[1]/step)-ly)
    aa=index(a);bb=index(b)
    if blocked[aa] or blocked[bb]:
        raise RuntimeError(('blocked endpoint',name,a,b,layer,bool(blocked[aa]),bool(blocked[bb])))
    Q=[(0.,0.,aa)];g={aa:0.};pred={}
    dirs=[(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)]
    while Q:
        _,d,cur=heapq.heappop(Q)
        if d>g[cur]+1e-9:continue
        if cur==bb:break
        for dx,dy in dirs:
            i,j=cur[0]+dx,cur[1]+dy
            if i<0 or j<0 or i>=blocked.shape[0] or j>=blocked.shape[1] or blocked[i,j]:continue
            if dx and dy and (blocked[i,cur[1]] or blocked[cur[0],j]):continue
            n=(i,j);cost=d+math.hypot(dx,dy)
            if cost<g.get(n,1e99):
                g[n]=cost;pred[n]=cur;heapq.heappush(Q,(cost+math.hypot(i-bb[0],j-bb[1]),cost,n))
    if bb not in g:raise RuntimeError(('no route',name,a,b,layer))
    path=[bb]
    while path[-1]!=aa:path.append(pred[path[-1]])
    path.reverse()
    # Remove raster staircase by searching straight obstacle-clear links.
    # Grid sampling includes 0.05 mm margin to the actual 0.20 mm DRC.
    def visible(u,v):
        dist=math.hypot(u[0]-v[0],u[1]-v[1]);n=max(1,math.ceil(dist*3))
        for k in range(n+1):
            i=round(u[0]+(v[0]-u[0])*k/n);j=round(u[1]+(v[1]-u[1])*k/n)
            if blocked[i,j]:return False
        return True
    smooth=[path[0]];i=0
    while i<len(path)-1:
        j=len(path)-1
        while j>i+1 and not visible(path[i],path[j]):j-=1
        smooth.append(path[j]);i=j
    path=smooth
    pts=[a]+[(round(xx[i],6),round(yy[j],6)) for i,j in path]+[b]
    simp=[]
    for q in pts:
        if simp and q==simp[-1]:continue
        while len(simp)>=2:
            u,v=simp[-2:];d1=(v[0]-u[0],v[1]-u[1]);d2=(q[0]-v[0],q[1]-v[1])
            if abs(d1[0]*d2[1]-d1[1]*d2[0])>1e-8 or d1[0]*d2[0]+d1[1]*d2[1]<0:break
            simp.pop()
        simp.append(q)
    for u,v in zip(simp,simp[1:]):B.track(name,u,v,width,layer)
    print(name,'layer',layer,'width',width,'route',simp)
    return simp
