"""101 x 36 mm rectangular PCB with four original-law G4 corners.
The tangent setback is 36*20/104, independent of the enclosure outline.
Native cubic Bezier segments approximating the parent G4 law to <0.5um."""
from pathlib import Path
import sys,numpy as np,pcbnew as p
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'mac-enclosure-profiles/source'))
from print_models.g4 import selected_profile
P=selected_profile('mac-mini')
W=101.;TOP=-59.2;REAR=-23.2;SETBACK=(REAR-TOP)*20/104
S=SETBACK/(P.half_width-P.tangent)
def transform(q,reverse):
    if reverse:q=q[::-1]
    return np.array([W/2+(q[0]-P.half_width)*S,TOP+(P.half_width-q[1])*S])
def half(a,b,rev):
    ts=np.linspace(a,b,17)
    for u,v in zip(ts,ts[1:]):
        q,d,*_=P.jets(np.array([u,v]),0)
        c=np.array([transform(x,rev) for x in (q[0],q[0]+(v-u)*d[0]/3,q[1]-(v-u)*d[1]/3,q[1])])
        t=np.linspace(0,1,65)
        calc=((1-t)**3)[:,None]*c[0]+(3*t*(1-t)**2)[:,None]*c[1]+(3*t*t*(1-t))[:,None]*c[2]+(t**3)[:,None]*c[3]
        actual=np.array([transform(q,rev) for q in P.position(u+(v-u)*t,0)])
        assert np.max(np.linalg.norm(calc-actual,axis=1))<.0005
        yield c
def profile():
    a=[*half(0,1,False),*half(1,0,True)]
    groups=[a,[q[::-1]*[1,-1]+[0,TOP+REAR] for q in reversed(a)],
            [q*[-1,-1]+[0,TOP+REAR] for q in a],[q[::-1]*[-1,1] for q in reversed(a)]]
    out=[]
    for i,g in enumerate(groups):
        out.extend(('bezier',q) for q in g)
        out.append(('line',np.array([g[-1][-1],groups[(i+1)%4][0][0]])))
    for (_,x),(_,y) in zip(out,out[1:]+out[:1]):assert np.linalg.norm(x[-1]-y[0])<1e-7
    return out
def draw(g):
    for k,q in profile():
        if k=='line':g.line(q[0],q[-1]);continue
        s=p.PCB_SHAPE(g.b);s.SetShape(p.SHAPE_T_BEZIER);s.SetLayer(p.Edge_Cuts);s.SetWidth(p.FromMM(.05))
        for fn,v in zip((s.SetStart,s.SetBezierC1,s.SetBezierC2,s.SetEnd),q):fn(g.pt(*v))
        s.RebuildBezierToSegmentsPointsList(p.FromMM(.001));g.b.Add(s)
