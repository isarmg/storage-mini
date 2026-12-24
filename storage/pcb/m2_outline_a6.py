"""A6 97 x 122 mm board; preserve G4 left corners, round the trimmed right edge.
Native Bézier primitives, no segmented approximation. A5 is retained as history.
"""
import numpy as np
from math import sqrt
from scipy.optimize import brentq
import pcbnew as p
import m2_outline as A5

U33=brentq(lambda u:A5.P.position(u,A5.OFFSET)[0]*A5.SCALE-33,0,1)
def profile():
 out=[]
 def line(a,b):out.append(('line',np.array([a,b])))
 def arc(a,m,b):out.append(('arc',np.array([a,m,b])))
 def curves(a,b,k,rev):out.extend(('bezier',v) for v in A5.curve(a,b,k,rev))
 # Keep part of original G4 front curve and join new R~3 corner with
 # exact shared endpoint/tangent. The right edge is X=36 (97 mm from -61).
 curves(0,U33,0,False)
 q,v,*_=A5.P.jets(U33,A5.OFFSET)
 q=A5.transform(q*A5.SCALE,0,False);v=A5.transform(v*A5.SCALE,0,False)
 v=v/np.linalg.norm(v)
 top=np.array([q,q+1.656854*v,(36,-59.656854),(36,-58)])
 out.append(('bezier',top))
 line((36,-58),(36,58))
 bot=top[::-1]*[1,-1]
 out.append(('bezier',bot))
 # top curve 0->U33 mirrored in Y, traversal reversed to bottom tangent.
 for c in reversed(list(A5.curve(0,U33,0,False))):
  out.append(('bezier',c[::-1]*[1,-1]))
 line((A5.T,61),(-A5.T,61))
 # original bottom-left corner and left straight.
 curves(0,1,2,False);curves(1,0,2,True)
 line(A5.transform(A5.P.position(0,A5.OFFSET)*A5.SCALE,2,True),A5.transform(A5.P.position(0,A5.OFFSET)*A5.SCALE,3,False))
 # original upper-left and unchanged front FPC slot, ending on straight.
 curves(0,1,3,False);curves(1,A5.U51,3,True)
 a=A5.transform(A5.P.position(A5.U51,A5.OFFSET)*A5.SCALE,3,True);b=A5.transform(A5.P.position(A5.U365,A5.OFFSET)*A5.SCALE,3,True)
 line(a,(-51,-55.7));arc((-51,-55.7),(-50.5-.5*sqrt(.5),-55.7+.5*sqrt(.5)),(-50.5,-55.2))
 line((-50.5,-55.2),(-37,-55.2));arc((-37,-55.2),(-37+.5*sqrt(.5),-55.7+.5*sqrt(.5)),(-36.5,-55.7))
 line((-36.5,-55.7),b);curves(A5.U365,0,3,True)
 line((-A5.T,-61),(A5.T,-61))
 for (_,a),(_,b) in zip(out,out[1:]+out[:1]):assert np.linalg.norm(a[-1]-b[0])<1e-7,(a,b)
 return out
def draw(g):
 for kind,xy in profile():
    if kind=='line':g.line(xy[0],xy[1])
    elif kind=='arc':g.line(xy[0],xy[2],mid=xy[1])
    else:
        s=p.PCB_SHAPE(g.b);s.SetLayer(p.Edge_Cuts);s.SetWidth(p.FromMM(.05));s.SetShape(p.SHAPE_T_BEZIER)
        for fn,v in zip((s.SetStart,s.SetBezierC1,s.SetBezierC2,s.SetEnd),xy):fn(g.pt(*v))
        s.RebuildBezierToSegmentsPointsList(p.FromMM(.001));g.b.Add(s)
