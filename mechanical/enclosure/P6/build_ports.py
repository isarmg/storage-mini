"""P6 cut study, mm. Run with cadquery-ocp-novtk 8.0.1.1.0.
An optional first argument points to the extracted GT-USB-7092A STEP.
"""
from pathlib import Path
import sys
from OCP.STEPControl import STEPControl_Reader,STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.gp import gp_Pnt,gp_Vec,gp_Dir,gp_Ax2,gp_Trsf
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Common,BRepAlgoAPI_Fuse
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform,BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.TopoDS import TopoDS_Compound
from OCP.BRep import BRep_Builder
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
def read(p):
    r=STEPControl_Reader()
    assert r.ReadFile(str(p))==IFSelect_RetDone
    r.TransferRoots()
    return r.OneShape()
def bounds(s):
    b=Bnd_Box()
    BRepBndLib.AddOptimal_s(s,b,False,False)
    return [round(x,5) for x in (*b.CornerMin().Coord(),*b.CornerMax().Coord())]
def solids(s):
    it=TopExp_Explorer(s,TopAbs_SOLID)
    while it.More():
        yield it.Current()
        it.Next()
def vol(s):
    props=GProp_GProps()
    BRepGProp.VolumeProperties_s(s,props)
    return props.Mass()

root=Path(__file__).resolve().parent
ports=[(-38,30.10),(38,30.11)]

def rounded(x,z,w,h,r,y,end=66):
    # X-Z section, true arcs extruded in the mating direction
    u,v=w/2-r,h/2-r
    def box(a,b):
        return BRepPrimAPI_MakeBox(gp_Pnt(x-a,y,z-b),2*a,end-y,2*b).Shape()
    tool=box(w/2,v)
    if u>0:
        tool=BRepAlgoAPI_Fuse(tool,box(u,h/2)).Shape()
    for i in {-u,u}:
        for j in (-v,v):
            axis=gp_Ax2(gp_Pnt(x+i,y,z+j),gp_Dir(0,1,0))
            cyl=BRepPrimAPI_MakeCylinder(axis,r,end-y).Shape()
            tool=BRepAlgoAPI_Fuse(tool,cyl).Shape()
    return tool

def write(name,*parts):
    path=root/('SM128-P6-'+name+'.step')
    w=STEPControl_Writer()
    for s in parts:
        assert BRepCheck_Analyzer(s).IsValid()
        assert w.Transfer(s,STEPControl_AsIs)==IFSelect_RetDone
    assert w.Write(str(path))==IFSelect_RetDone
    s=read(path)
    assert BRepCheck_Analyzer(s).IsValid() and len(list(solids(s)))==len(parts)
    assert all(abs(v-b)<.001 for v,b in zip(bounds(s),[-64,-64,0,64,64,50]))
    print(name,bounds(s),len(parts),'solid(s)')
    return s

def distance(s,t):
    d=BRepExtrema_DistShapeShape(s,t)
    assert d.IsDone() and d.Value()>.001
    return round(d.Value(),4)

def fit_study(lower):
    import json
    data=json.loads((root.parents[2]/'electrical/mainboard/placement.json').read_text())
    assert data['revision']=='HX470-P6' and not data['usb_tabs']
    refs={c['ref']:c for c in data['components']}
    poly=BRepBuilderAPI_MakePolygon()
    for x,y in data['outline']:
        poly.Add(gp_Pnt(x,y,23.45))
    poly.Close()
    board=BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(poly.Wire()).Face(),gp_Vec(0,0,1.6)).Shape()
    def drill(x,y,r):
        return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,23),gp_Dir(0,0,1)),r,3).Shape()
    for i in range(1,5):
        p=refs['H'+str(i)]
        board=BRepAlgoAPI_Cut(board,drill(p['x'],p['y'],1.1)).Shape()
    bodies=[]
    for j,(x,z) in enumerate(ports):
        q=refs['J'+str(j+3)]
        assert (q['x'],q['y'],q['d'])==(x,56.25,14.3)
        for y,r in [(57.9,.5),(50.3,.55 if j else .6)]:
            board=BRepAlgoAPI_Cut(board,drill(x,y,r)).Shape()
        for cx in (x-3,x+3):
            for y in (50.05,58.15):
                slot=BRepPrimAPI_MakeBox(gp_Pnt(cx-.3,y-.525,23),.6,1.05,3).Shape()
                for dy in [-.525,.525]:
                    slot=BRepAlgoAPI_Fuse(slot,drill(cx,y+dy,.3)).Shape()
                board=BRepAlgoAPI_Cut(board,slot).Shape()
        # Rear bounding box and hollow front only. No terminals, contacts or stakes.
        rear=BRepPrimAPI_MakeBox(gp_Pnt(x-2.26,49.1,25.05),4.52,9.65,9.83).Shape()
        front=rounded(x,z,3.8,8.94,1.9,58.7,63.4)
        body=BRepAlgoAPI_Fuse(rear,front).Shape()
        body=BRepAlgoAPI_Cut(body,rounded(x,z,3.26,8.4,1.63,58.9,64)).Shape()
        print('J'+str(j+3),'trial distance',distance(lower,body),flush=True)
        bodies.append(body)
    write('fit-study',lower,board,*bodies)

if __name__=='__main__':
    lower=read(root.parent/'SM128-L50-lower-housing.step')
    lid=read(root.parent/'SM128-L50-top-lid.step')
    tr=gp_Trsf()
    tr.SetTranslation(gp_Vec(0,0,48))
    lid=BRepBuilderAPI_Transform(lid,tr,True).Shape()
    for x,z in ports:
        # One constant-section through opening per connector. Preserve the outer wall.
        tool=rounded(x,z,5.6,10.9,2.4,59)
        cut=BRepAlgoAPI_Cut(lower,tool)
        cut.SimplifyResult()
        new=cut.Shape()
        # For the 2 mm wall the projected opening removes about 112 mm³.
        removed=vol(lower)-vol(new)
        print(x,'through opening removed (mm^3)',round(removed,3))
        assert 111 < removed < 114
        lower=new
    lower=write('lower-housing',lower)
    write('enclosure',lower,lid)
    fit_study(lower)
    for x,z in ports:
        print(x,'shell clearance (mm)',distance(lower,rounded(x,z,3.8,8.94,1.9,59,63.4)))
        # A flush plug shoulder is only a trial gauge. Report the axial
        # setback needed to clear the curved wall for this specific profile.
        gauge=rounded(x,z,7,13,2.5,63.4,70)
        overlap=BRepAlgoAPI_Common(lower,gauge).Shape()
        setback=max(0,bounds(overlap)[4]-63.4) if vol(overlap)>1e-6 else 0
        print(x,'flush gauge overlap (mm^3)',round(vol(overlap),4),
              'minimum shoulder setback (mm)',round(setback,4))
    if len(sys.argv)>1:
        model=read(sys.argv[1])
        tr.SetValues(0,0,-1,37.98, 1,0,0,58.3, 0,-1,0,30.105)
        model=BRepBuilderAPI_Transform(model,tr,True).Shape()
        print('J4',bounds(model),'wall distance (mm)',distance(lower,model))
