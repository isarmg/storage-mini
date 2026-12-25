"""Tangent R1 corners for orthogonal stepped profiles (true arcs, not faceted)."""
import math
RADIUS=1.0
def rounded(poly,r=RADIUS):
 out=[]
 for i,q in enumerate(poly):
  a,b=poly[i-1],poly[(i+1)%len(poly)]
  d0=math.dist(a,q);d1=math.dist(b,q);assert min(d0,d1)>2*r
  u=((a[0]-q[0])/d0,(a[1]-q[1])/d0);v=((b[0]-q[0])/d1,(b[1]-q[1])/d1);assert abs(u[0]*v[0]+u[1]*v[1])<1e-9
  s=tuple(q[j]+u[j]*r for j in range(2));e=tuple(q[j]+v[j]*r for j in range(2))
  m=tuple(q[j]+(u[j]+v[j])*r*(1-1/math.sqrt(2))for j in range(2))
  out.append((s,m,e))
 return out
def solid(cq,poly,z=12,t=1.6):
 a=rounded(poly);w=cq.Workplane('XY').moveTo(*a[0][0]).threePointArc(a[0][1],a[0][2])
 for s,m,e in a[1:]:w=w.lineTo(*s).threePointArc(m,e)
 return w.close().extrude(t).translate((0,0,z)).val()
