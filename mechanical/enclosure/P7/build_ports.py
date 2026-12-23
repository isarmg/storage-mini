"""P7. Python with cadquery-ocp-novtk 8.0.1.1.0.
Optional argument: unpacked JAE K3D-SJ122944 STEP (for checking only).
"""
from pathlib import Path
import sys,json
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge,BRepBuilderAPI_MakeWire
from OCP.GC import GC_MakeArcOfCircle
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
usb=json.loads((root.parents[2]/"design.json").read_text())["usb_c"]
ports=list(zip(usb["x_mm"],usb["trial_center_z_mm"]))
shift=usb["trial_mouth_y_mm"]-60.8
DATUM=usb["datum_y_mm"]
MOUTH=usb["trial_mouth_y_mm"]
OPENING=tuple(usb["through_opening_mm"][k] for k in ("width","height","radius"))
POCKET=tuple(usb["internal_relief_mm"][k] for k in ("width","height","radius","end_y"))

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
    path=root/('SM128-P7-'+name+'.step')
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


def pcb(data):
    outline=data['outline']
    arcs={(tuple(a),tuple(b)):m for a,m,b in data['usb_arcs']}
    def pt(xy):return gp_Pnt(*xy,23.50)
    wire=BRepBuilderAPI_MakeWire()
    for a,b in zip(outline,outline[1:]+outline[:1]):
        m=arcs.get((tuple(a),tuple(b)))
        edge=BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(pt(a),pt(m),pt(b)).Value()) if m else BRepBuilderAPI_MakeEdge(pt(a),pt(b))
        wire.Add(edge.Edge())
    face=BRepBuilderAPI_MakeFace(wire.Wire()).Face()
    board=BRepPrimAPI_MakePrism(face,gp_Vec(0,0,1.6)).Shape()
    def slot(x,y,w,d):
        r=min(w,d)/2
        u,v=w/2-r,d/2-r
        def end(a,b):
            return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(a,b,23),gp_Dir(0,0,1)),r,3).Shape()
        if u==v==0:return end(x,y)
        s=BRepPrimAPI_MakeBox(gp_Pnt(x-(u or r),y-(v or r),23),2*(u or r),2*(v or r),3).Shape()
        for k in (-1,1):s=BRepAlgoAPI_Fuse(s,end(x+k*u,y+k*v)).Shape()
        return s
    for q in data['components']:
        if q['ref'] in ('H1','H2','H3','H4'):
            board=BRepAlgoAPI_Cut(board,slot(q['x'],q['y'],2.2,2.2)).Shape()
    for x,z in ports:
        holes=[(-4.25,0,.85,.85),(4.25,0,1.15,.85)]
        for s in (-1,1):
            holes.append((s*4.40,-1.625,1.5,.75))
            holes.extend((s*6.25,y,.75,l) for y,l in [(.1,1.5),(3.15,1.7),(5.85,1.7)])
        for dx,dy,w,d in holes:
            board=BRepAlgoAPI_Cut(board,slot(x+dx,DATUM+dy,w,d)).Shape()
    return board

def trial(x,z):
    # Simplified mounting bracket and hollow horizontal shell.
    shell=rounded(x,z,8.94,3.14,1.29,53.4+shift,MOUTH)
    rim=BRepPrimAPI_MakeBox(gp_Pnt(x-5.1,50.45+shift,25.10),10.2,4.3,2.1).Shape()
    cap=BRepPrimAPI_MakeBox(gp_Pnt(x-4.8,53.1+shift,26.44),9.6,3.2,1.21).Shape()
    for part in [rim,cap]+[BRepPrimAPI_MakeBox(gp_Pnt(x+sign*5.55-.825,51+shift,25.1),1.65,7.7,.5).Shape() for sign in (-1,1)]:
        shell=BRepAlgoAPI_Fuse(shell,part).Shape()
    return BRepAlgoAPI_Cut(shell,rounded(x,z,8.64,2.84,1.14,55.8+shift,62+shift)).Shape()

if __name__=='__main__':
    data=json.loads((root.parents[2]/'electrical/mainboard/placement.json').read_text())
    assert data['revision']=='HX470-P7' and data['usb_axis_z_mm']==25==data['board_top_z_candidate_mm']-.10
    assert data['pcb_thickness_mm']==1.6 and data['port_mouth_y_mm']==MOUTH
    lower=read(root.parent/'SM128-L50-lower-housing.step')
    lid=read(root.parent/'SM128-L50-top-lid.step')
    tr=gp_Trsf()
    tr.SetTranslation(gp_Vec(0,0,48))
    lid=BRepBuilderAPI_Transform(lid,tr,True).Shape()
    for x,z in ports:
        tool=rounded(x,z,*OPENING,59)
        pocket=rounded(x,z,*POCKET[:3],59,POCKET[3])
        tool=BRepAlgoAPI_Fuse(tool,pocket).Shape()
        cut=BRepAlgoAPI_Cut(lower,tool)
        cut.SimplifyResult()
        print(x,'removed volume',vol(lower)-vol(cut.Shape()))
        assert 0 < vol(lower)-vol(cut.Shape()) < 180
        lower=cut.Shape()
    lower=write('lower-housing',lower)
    write('enclosure',lower,lid)
    board=pcb(data)
    clash=BRepAlgoAPI_Common(lower,board)
    assert clash.IsDone()
    print("Housing-PCB overlap",vol(clash.Shape()),flush=True)
    assert abs(vol(clash.Shape()))<.00001
    write('fit-study',lower,board,*[trial(x,z) for x,z in ports])
    for x,z in ports:
        plug=rounded(x,z,13,7,2.5,usb["mated_overmold_min_front_y_mm"],70)
        print(x,'13x7 gauge distances to wall and board',distance(lower,plug),distance(board,plug))
        for dx in (-.15,.15):
            for dz in (-.15,.15):
                pin=rounded(x+dx,z+dz,8.4,2.6,1.1,MOUTH,65)
                assert distance(lower,pin)>=.64
    if len(sys.argv)>1:
        source=read(sys.argv[1])
        for x,z in ports:
            # CAD X is drawing X. CAD Y is up and +Z is insertion face.
            tr.SetValues(1,0,0,x,0,0,1,55.8+shift,0,1,0,z)
            body=BRepBuilderAPI_Transform(source,tr,True).Shape()
            print(x,'JAE envelope',bounds(body))
            collision=BRepAlgoAPI_Common(board,body)
            assert collision.IsDone()
            print('PCB overlap mm^3',vol(collision.Shape()))
            assert abs(vol(collision.Shape()))<.00001
            print('JAE minimum wall distance',distance(lower,body))
