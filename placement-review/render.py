"""Create the self-contained inspection view directly from the KiCad files."""
from build import PAIRS, ROOT, H, A25, read, rows, write
import json
import math
import pcbnew as pcb

def vec(pt):
    return [round(pt.x/1e6,5),round(pt.y/1e6,5)]

def rect(box):
    return vec(box.GetOrigin()) + vec(box.GetSize())

def outline(board):
    edges=[]
    for e in board.GetDrawings():
        if e.GetLayer()!=pcb.Edge_Cuts:
            continue
        s,t=vec(e.GetStart()),vec(e.GetEnd())
        pts=[s,t]
        if e.GetClass()=="PCB_SHAPE" and e.GetShape()==pcb.SHAPE_T_ARC:
            u,v=vec(e.GetCenter())
            a=math.atan2(s[1]-v,s[0]-u)
            da=(math.atan2(t[1]-v,t[0]-u)-a+math.pi)%(2*math.pi)-math.pi
            r=math.hypot(s[0]-u,s[1]-v)
            pts=[s]+[[round(u+r*math.cos(a+da*i/32),5),round(v+r*math.sin(a+da*i/32),5)] for i in range(1,32)]+[t]
        edges.append(pts)
    path=edges.pop()
    while edges:
        dist,k,i=min((math.dist(path[-1],e[i]),k,i) for k,e in enumerate(edges) for i in (0,-1))
        assert dist<.01,dist
        edge=edges.pop(k)
        path.extend((edge if i==0 else edge[::-1])[1:])
    assert math.dist(path[-1],path[0])<.01
    return path

def board_data(name,path):
    b=pcb.LoadBoard(str(path.with_suffix(".kicad_pcb")))
    data={}
    for f in b.GetFootprints():
        r=f.GetReference()
        cy=f.GetCourtyard(pcb.B_CrtYd if f.IsFlipped() else pcb.F_CrtYd)
        pads=[]
        for p in f.Pads():
            pads.append([*rect(p.GetBoundingBox()),int(p.GetShape()==pcb.PAD_SHAPE_CIRCLE),
                         p.GetNumber(),p.GetNetname(),*vec(p.GetDrillSize())])
        data[r]=dict(v=f.GetValue(),s="B" if f.IsFlipped() else "F",xy=vec(f.GetPosition()),
                     bb=rect(cy.BBox() if cy.OutlineCount() else f.GetBoundingBox(False,False)),
                     pads=pads,dnp=bool(f.GetAttributes() & pcb.FP_DNP),lib=str(f.GetFPID().GetLibItemName()))
    tracks=[]
    for t in b.GetTracks():
        via=t.GetClass()=="PCB_VIA"
        width=pcb.Cast_to_PCB_VIA(t).GetWidth(pcb.F_Cu) if via else t.GetWidth()
        tracks.append([*vec(t.GetStart()),*vec(t.GetEnd()),width/1e6,"V" if via else "F" if t.GetLayer()==pcb.F_Cu else "B"])
    return dict(parts=data,edge=outline(b),moves=rows(name),tracks=tracks,stats=json.loads(read(ROOT/"validation.json"))[name])

if __name__=="__main__":
    boards={name:board_data(name,dst) for name,(_,dst) in PAIRS.items()}
    payload=json.dumps(boards,ensure_ascii=False,separators=(",",":")).replace("</","<\\/")
    write(ROOT/"layout.html",read(ROOT/"viewer.in.html").replace("/*DATA*/null",payload))
