"""Three individually isolated 12 V storage feeds. Incremental to A24.
All power parts DNP; no system enable or qualified master regulator.
"""
import json,copy,math
from pathlib import Path
import pcbnew as p
R=Path(__file__).resolve().parent
G='GND'; BUS='TRAY12_SRC'
UNITS=[('J5','U27',-39,-37.7),('J6','U28',39,-32),('J9','U56',38,-48.75)]
# Same real manufacturer's connector footprint and RPW0010A as earlier candidates.
def xy(x,y):return p.VECTOR2I(round((x+75)*1e6),round((y+75)*1e6))
def pos(v):return tuple(round(p.ToMM(x)-75,6) for x in v)
def pad(f,n):
 a=[q for q in f.Pads() if q.GetNumber()==str(n) and q.IsOnLayer(p.F_Cu if f.GetLayer()==p.F_Cu else p.B_Cu)]
 if f.GetReference() in ('U27','U28','U56') and str(n) in ('1','4','7','10'):
  dx,dy={'1':(-.9,-.7),'4':(-.9,.7),'7':(.9,.7),'10':(.9,-.7)}[str(n)];x,y=pos(f.GetPosition())
  return min(a,key=lambda q:math.dist(pos(q.GetPosition()),(x+dx,y+dy)))
 return a[0]
def bbox(f):
 q=f.GetBoundingBox(False,False);return tuple(p.ToMM(z)-75 for z in (q.GetLeft(),q.GetTop(),q.GetRight(),q.GetBottom()))
def apply(b,items,routing=True):
    old={i['ref']:i for i in items};fs={f.GetReference():f for f in b.GetFootprints()}
    def clone(oldref,newref,x,y,val,group,angle=None):
        assert newref not in fs
        f=p.Cast_to_FOOTPRINT(fs[oldref].Duplicate(False));f.SetReference(newref);f.SetValue(val);f.SetPosition(xy(x,y))
        if angle is not None:f.SetOrientationDegrees(angle)
        f.SetAttributes(f.GetAttributes()|p.FP_DNP)
        for q in f.Pads():q.SetNetCode(0)
        b.Add(f);fs[newref]=f
        q=copy.deepcopy(old[oldref]);q.update(ref=newref,x=x,y=y,value=val,group=group,rot=f.GetOrientationDegrees(),pads=f.GetPadCount())
        items.append(q);old[newref]=q
        return f
    clone('J6','J9',38,-41,'12V tray C dedicated / Molex 205338-0002 / DNP','TRAY_C',90)
    clone('U28','U56',38,-48.75,'TPS259470LRPWR / tray C isolation / DNP','TRAY_C',0)
    for j,u,_,_ in UNITS:
        for ref in (j,u):
            f=fs[ref];f.SetAttributes(f.GetAttributes()|p.FP_DNP)
    # Low-profile backside auxiliaries fitted to existing measured gaps.
    # Place close to the corresponding front IC, preserving all other A24 footprints.
    reserve=[]
    for j,u,cx,cy in UNITS:
        reserve.extend((cx+a,cy+b) for a,b in [(-2,-1.4),(-2.35,-.225),(-.25,-2),(-.25,-2.8),(.25,2),(.25,3),(2,1.4),(2.4,.225),(2.1,-1)])
        if j=='J5':reserve.extend([(cx+2,cy+2.5),(cx+1.7,cy-4.1)])
        s=1 if j in ('J5','J9') else -1
        for z in ('1','2'):
            if j=='J9' and z=='1':reserve.extend([(35.2,-37.5),(36.2,-37.5)]);continue
            x,y=pos(pad(fs[j],z).GetPosition());reserve.extend([(x+s*1.5,y),(x+s*2.4,y)])
    def free(x,y,w,h,side):
        l,t,r,d=x-w/2,y-h/2,x+w/2,y+h/2
        if min(l+58,58-r,t+58,58-d)<.7:return False
        if any(l-.5<a<r+.5 and t-.5<b<d+.5 for a,b in reserve):return False
        for ff in fs.values():
            if ff.GetLayer()!=side:continue
            a,b_,c,e=bbox(ff)
            if l<c+.25 and r>a-.25 and t<e+.25 and d>b_-.25:return False
        return True
    def newlocal(template,ref,cx,cy,val,group,preferred=None):
        bx=bbox(fs[template]);w=bx[2]-bx[0];h=bx[3]-bx[1]
        candidates=[]
        for ix in range(-14,15):
            for iy in range(-14,15):
                x=round(cx+ix*.5,3);y=round(cy+iy*.5,3)
                if preferred:score=math.dist((x,y),preferred)+.2*math.dist((x,y),(cx,cy))
                else:score=math.dist((x,y),(cx,cy))
                candidates.append((score,x,y))
        for _,x,y in sorted(candidates):
            if free(x,y,w,h,p.B_Cu):return clone(template,ref,x,y,val,group,0)
        raise RuntimeError(('no space',ref))
    configs=[]
    for i,(j,u,cx,cy) in enumerate(UNITS,1):
        group='TRAY_'+chr(64+i);base=460+i*10
        # Existing earlier two pairs of 0603 bypass lands remain at original locations.
        if i<=2:
            cf=[fs[f'C{340+2*(i-1)+n}'] for n in range(2)]
            er=fs[f'R{302+3*(i-1)}']
            for ff in cf:
                ff.SetValue('1uF 25V X7R 0603 / local 12V bypass / DNP');old[ff.GetReference()]['value']=ff.GetValue();ff.SetAttributes(ff.GetAttributes()|p.FP_DNP)
            er.SetValue('10k 1% / tray enable default OFF / DNP');old[er.GetReference()]['value']=er.GetValue();er.SetAttributes(er.GetAttributes()|p.FP_DNP)
        else:
            cf=[newlocal('C340',f'C{base+n}',cx,cy,'1uF 25V X7R 0603 / local 12V bypass / DNP',group,(cx-3+6*n,cy-2)) for n in range(2)]
            er=newlocal('R302',f'R{base+1}',cx,cy,'10k 1% / tray enable default OFF / DNP',group,(34,-50.25))
        ovh=newlocal('R302',f'R{base+2}',cx,cy,'100k 0.1% / OVLO top / DNP',group,(cx-4,cy+1))
        ovl=newlocal('R302',f'R{base+3}',cx,cy,'10k 0.1% / OVLO bottom / DNP',group,(cx-4,cy+2))
        ri=newlocal('R302',f'R{base+4}',cx,cy,'909R 1% / local OCP screening / DNP',group,(cx+3,cy-1))
        cd=newlocal('C344',f'C{base+2}',cx,cy,'6.8nF 25V X7R / slew candidate / DNP',group,(-34,-33) if i==1 else (cx+3,cy+1))
        configs.append((i,j,u,cx,cy,cf,er,ovh,ovl,ri,cd))
    if routing:
        from host12_a26_route import route
        route(b,fs,configs)
    return configs
if __name__=='__main__':
    import sys
    inp=Path(sys.argv[1]);meta=json.loads(Path(sys.argv[2]).read_text());b=p.LoadBoard(str(inp));apply(b,meta['components'],routing='--placement' not in sys.argv)
    p.SaveBoard(str(R/'SM128-mainboard.kicad_pcb'),b);(R/'placement.json').write_text(json.dumps(meta,indent=2)+'\n')
    from hx_placement import inventory
    inventory(R,meta['components'])
