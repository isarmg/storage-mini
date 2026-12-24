"""Original G4 analytic source vs native KiCad Bezier approximation.
Cubic native representation is tangent-matched and quantified, not exact degree-7 G4."""
import json,math,numpy as np
import m2_outline_a16 as G
P=G.P
def curvature(d,dd):
 return (d[0]*dd[1]-d[1]*dd[0])/(np.linalg.norm(d)**3)
def jets(k,q,at_end):
 if k=='line':
  return q[-1]-q[0],np.zeros(2)
 if not at_end:return 3*(q[1]-q[0]),6*(q[2]-2*q[1]+q[0])
 return 3*(q[-1]-q[-2]),6*(q[-1]-2*q[-2]+q[-3])
pr=G.profile();jumps=[];angles=[]
for (k,q),(l,r) in zip(pr,pr[1:]+pr[:1]):
 d,dd=jets(k,q,True);e,ee=jets(l,r,False)
 jumps.append(abs(curvature(d,dd)-curvature(e,ee)))
 angles.append(math.degrees(math.acos(np.clip(np.dot(d,e)/(np.linalg.norm(d)*np.linalg.norm(e)),-1,1))))
errs=[]
for a,b,rev in ((0,1,False),(1,0,True)):
 for (u,v),c in zip(zip(np.linspace(a,b,17),np.linspace(a,b,17)[1:]),G.half(a,b,rev)):
  t=np.linspace(0,1,257);calc=((1-t)**3)[:,None]*c[0]+(3*t*(1-t)**2)[:,None]*c[1]+(3*t*t*(1-t))[:,None]*c[2]+(t**3)[:,None]*c[3]
  actual=np.array([G.transform(q,rev) for q in P.position(u+(v-u)*t,0)])
  errs.extend(np.linalg.norm(calc-actual,axis=1))
print(json.dumps({'source_original_G4':True,'source_corner_tangent_setback_mm':G.SETBACK,'native_cubics':128,'native_straights':4,'max_sampled_point_fit_error_mm':float(max(errs)),'max_tangent_discontinuity_deg':max(angles),'max_native_curvature_jump_per_mm':max(jumps),'exact_G4_in_native_cubic_representation':False,'note':'Source is original analytic G4 law scaled; KiCad native cubic approximates it tangent-matched. Exact high-order G4 in cubic Edge.Cuts not claimed.'},indent=2))
