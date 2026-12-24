"""122 mm drive PCB profile from the existing 128 mm enclosure G4 law.
KiCad supports native cubic Bézier Edge.Cuts, not the enclosure's degree-7 spline.
Generate tangent-matched spans directly from the analytic 3 mm inward offset.
"""
from pathlib import Path
from math import sqrt
import sys
import numpy as np
from scipy.optimize import brentq
import pcbnew as p
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'mac-enclosure-profiles'/'source'))
from print_models.g4 import selected_profile

SCALE=128/127
OFFSET=3/SCALE
P=selected_profile('mac-mini')
T=float(P.position(0,OFFSET)[0]*SCALE)
U51=brentq(lambda u:P.position(u,OFFSET)[0]*SCALE-51,0,1)
U365=brentq(lambda u:P.position(u,OFFSET)[0]*SCALE-36.5,0,1)
def rot(xy,k):
    x,y=xy
    return np.array([(x,y),(-y,x),(-x,-y),(y,-x)][k])
def transform(xy,k,reverse):
    # clockwise traversal: upper-right half starts horizontally.
    v=np.array(xy)
    if reverse:v=v[::-1]
    return rot(np.array([v[0],-v[1]]),k)
def controls(a,b,k,rev):
    q,v,*_=P.jets(np.array([a,b]),OFFSET)
    q*=SCALE;v*=SCALE
    return np.array([transform(x,k,rev) for x in (q[0],q[0]+(b-a)*v[0]/3,q[1]-(b-a)*v[1]/3,q[1])])
def curve(a,b,k,rev):
    n=max(1,int(np.ceil(abs(b-a)*16)))
    u=np.linspace(a,b,n+1)
    for x,y in zip(u,u[1:]):
        c=controls(x,y,k,rev)
        s=np.linspace(0,1,129)
        pq=((1-s)**3)[:,None]*c[0]+(3*s*(1-s)**2)[:,None]*c[1]+(3*s*s*(1-s))[:,None]*c[2]+(s**3)[:,None]*c[3]
        exact=np.array([transform(v*SCALE,k,rev) for v in P.position(x+(y-x)*s,OFFSET)])
        assert np.linalg.norm(pq-exact,axis=1).max()<.0005
        yield c
def profile():
    """List native outer segments, including only the unchanged left-front FPC opening."""
    out=[]
    def straight(a,b):out.append(('line',np.array([a,b])))
    def arc(a,m,b):out.append(('arc',np.array([a,m,b])))
    def curves(a,b,k,rev):out.extend(('bezier',v) for v in curve(a,b,k,rev))
    # top-right, bottom-right, bottom-left full corners
    for k in range(3):
        curves(0,1,k,False)
        curves(1,0,k,True)
        # join to next corner
        straight(transform(P.position(0,OFFSET)*SCALE,k,True),transform(P.position(0,OFFSET)*SCALE,k+1,False))
    # upper-left first half then partial second half. The two x coordinates of
    # the original FPC opening remain unchanged; curve intersection is exact.
    curves(0,1,3,False)
    curves(1,U51,3,True)
    a=transform(P.position(U51,OFFSET)*SCALE,3,True)
    b=transform(P.position(U365,OFFSET)*SCALE,3,True)
    # k=3, reverse ends upper straight: x=-x, y=-y
    assert abs(a[0]+51)<1e-7 and abs(b[0]+36.5)<1e-7
    straight(a,(-51,-55.7))
    arc((-51,-55.7),(-50.5-.5*sqrt(.5),-55.7+.5*sqrt(.5)),(-50.5,-55.2))
    straight((-50.5,-55.2),(-37,-55.2))
    arc((-37,-55.2),(-37+.5*sqrt(.5),-55.7+.5*sqrt(.5)),(-36.5,-55.7))
    straight((-36.5,-55.7),b)
    curves(U365,0,3,True)
    straight((-T,-61),(T,-61))
    for (_,a),(_,b) in zip(out,out[1:]+out[:1]):
        assert np.linalg.norm(a[-1]-b[0])<1e-7,(a,b)
    return out
def draw(g):
    for kind,xy in profile():
        if kind=='line':g.line(xy[0],xy[1])
        elif kind=='arc':g.line(xy[0],xy[2],mid=xy[1])
        else:
            s=p.PCB_SHAPE(g.b);s.SetLayer(p.Edge_Cuts);s.SetWidth(p.FromMM(.05));s.SetShape(p.SHAPE_T_BEZIER)
            for fn,v in zip((s.SetStart,s.SetBezierC1,s.SetBezierC2,s.SetEnd),xy):fn(g.pt(*v))
            s.RebuildBezierToSegmentsPointsList(p.FromMM(.001))
            g.b.Add(s)

# A5 through-board copper bridge: outside all five nominal drive envelopes.
BRIDGE_HOLE=(34.,44.5,51.,55.,1.5) # x0,y0,x1,y1,inside radius
BRIDGE_METAL=(34.5,45.,50.5,54.5,1.) # uniform 0.5 mm offset
def hole(g):
    x0,y0,x1,y1,r=BRIDGE_HOLE
    h=r*sqrt(.5)
    g.line((x0+r,y0),(x1-r,y0))
    g.line((x1-r,y0),(x1,y0+r),mid=(x1-r+h,y0+r-h))
    g.line((x1,y0+r),(x1,y1-r))
    g.line((x1,y1-r),(x1-r,y1),mid=(x1-r+h,y1-r+h))
    g.line((x1-r,y1),(x0+r,y1))
    g.line((x0+r,y1),(x0,y1-r),mid=(x0+r-h,y1-r+h))
    g.line((x0,y1-r),(x0,y0+r))
    g.line((x0,y0+r),(x0+r,y0),mid=(x0+r-h,y0+r-h))
