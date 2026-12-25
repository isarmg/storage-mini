"""A35 missing USB protection / 3-tray sideband support, physical DNP placement only."""
from pathlib import Path
import json,uuid,pcbnew as p
H=Path(__file__).resolve().parent
NS=uuid.UUID('c6e1e9b8-9891-4b45-b0aa-071b82053e35')
def ident(ref,kind):
    return p.KIID(str(uuid.uuid5(NS,ref+'/'+kind)))
def xyz(x,y):return p.VECTOR2I(round((x+75)*1e6),round((y+75)*1e6))
def package(name,body,court,pads,model,center=None,paste=()):
    w,d=body;a,b=court
    f=[f'(footprint "{name}" (version 20241229) (generator pcbnew) (layer "F.Cu") (attr smd)',
       f'(descr "Texas Instruments source package drawing: {name}; placement candidate")',
       f'(property "Reference" "REF**" (at 0 0) (layer "F.Fab") (effects (font (size 0.7 0.7) (thickness 0.12))))',
       f'(property "Value" "{name}" (at 0 0) (layer "F.Fab") (effects (font (size 0.7 0.7) (thickness 0.12)) hide))',
       f'(fp_rect (start {-w/2:g} {-d/2:g}) (end {w/2:g} {d/2:g}) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))',
       f'(fp_rect (start {-a/2:g} {-b/2:g}) (end {a/2:g} {b/2:g}) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd"))',
       f'(fp_circle (center {-w/2+.22:g} {-d/2+.22:g}) (end {-w/2+.32:g} {-d/2+.22:g}) (stroke (width 0.1) (type solid)) (fill none) (layer "F.Fab"))']
    for i,x,y,sx,sy in pads:
        f.append(f'(pad "{i}" smd roundrect (at {x:g} {y:g}) (size {sx:g} {sy:g}) (layers "F.Cu" "F.Mask" "F.Paste") (roundrect_rratio {min(.25,.05/min(sx,sy)):g}))')
    if center:
        i,w,d=center;f.append(f'(pad "{i}" smd roundrect (at 0 0) (size {w:g} {d:g}) (layers "F.Cu" "F.Mask") (roundrect_rratio 0.04))')
        for x,y,w,d in paste:f.append(f'(pad "" smd rect (at {x:g} {y:g}) (size {w:g} {d:g}) (layers "F.Paste"))')
    f.extend([f'(model "${{KIPRJMOD}}/models/{model}" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))',')'])
    return '\n'.join(f)+'\n'
def model_file(w,d,h,leads=()):
    def box(x,y,z,sx,sy,sz,col):
        v=lambda arr:' '.join(f'{a/2.54:.6f}' for a in arr)
        return f'Transform {{ translation {v((x,y,z))} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {col} shininess 0.35 }} }} geometry Box {{ size {v((sx,sy,sz))} }} }} ] }}'
    text=['#VRML V2.0 utf8','',box(0,0,h/2,w,d,h,'0.13 0.13 0.15'),box(-w/2+.24,d/2-.24,h+.005,.23,.23,.01,'0.62 0.62 0.6')]
    for x,y,sx,sy in leads:text.append(box(x,y,.09,sx,sy,.18,'0.65 0.65 0.62'))
    return '\n'.join(text)+'\n'
def library_files():
    files={}
    pad_bqa=[(1,-.25,-1.4,.25,.6),(14,.25,-1.4,.25,.6),(7,-.25,1.4,.25,.6),(8,.25,1.4,.25,.6)]
    pad_bqa +=[(2+i,-1.15,-1+i*.5,.6,.25) for i in range(5)]+[(13-i,1.15,-1+i*.5,.6,.25) for i in range(5)]
    files['SM128_TI.pretty/TI_BQA0014A_A35.kicad_mod']=package('TI_BQA0014A_A35',(2.5,3),(3.4,3.9),pad_bqa,'a35_bqa_2.5_3_0.8.wrl',(15,1,1.5),[(0,0,.95,1.38)])
    files['models/a35_bqa_2.5_3_0.8.wrl']=model_file(2.5,3,.8)
    pad_dgk=[(1+i,-2.2,-.975+i*.65,1.4,.45) for i in range(4)]+[(8-i,2.2,-.975+i*.65,1.4,.45) for i in range(4)]
    files['SM128_TI.pretty/TI_DGK0008A_A35.kicad_mod']=package('TI_DGK0008A_A35',(3,3),(6.4,3.6),pad_dgk,'a35_dgk_3_3_1.1.wrl')
    files['models/a35_dgk_3_3_1.1.wrl']=model_file(3,3,1.1,[(s*1.98,.975-i*.65,1.04,.31) for s in (-1,1) for i in range(4)])
    pad_ruk=[(1+i,-1.4,-.8+.4*i,.6,.2) for i in range(5)]+[(6+i,-.8+.4*i,1.4,.2,.6) for i in range(5)]+[(11+i,1.4,.8-.4*i,.6,.2) for i in range(5)]+[(16+i,.8-.4*i,-1.4,.2,.6) for i in range(5)]
    files['SM128_TI.pretty/TI_RUK0020B_A35.kicad_mod']=package('TI_RUK0020B_A35',(3,3),(3.9,3.9),pad_ruk,'ic_3_3_0.8.wrl',(21,1.7,1.7),[(x,y,.75,.75) for x in (-.47,.47) for y in (-.47,.47)])
    return files
def load_part(board,r):
    lib,name=r['pattern'].split('/')
    f=p.FootprintLoad(str(H/(lib+'.pretty')),name);assert f,name
    f.SetFPID(p.LIB_ID(lib,name))
    f.SetParent(board)
    if (f.GetLayer()==p.F_Cu)!=(r['side']=='F'):f.Flip(f.GetPosition(),True)
    f.SetOrientationDegrees(r.get('rot',0));f.SetPosition(xyz(r['x'],r['y']))
    f.SetReference(r['ref']);f.SetValue(r['value'])
    f.SetAttributes(f.GetAttributes()|p.FP_DNP|p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES)
    for a in f.Pads():a.SetNetCode(0)
    f.Reference().SetPosition(f.GetPosition());f.Reference().SetLayer(p.F_Fab if r['side']=='F' else p.B_Fab);f.Reference().SetVisible(True);f.Value().SetVisible(False)
    # Deterministic identifiers are only for newly generated objects. All prior objects remain unchanged.
    f.SetUuid(ident(r['ref'],'footprint'))
    for prefix,objects in [('pad',list(f.Pads())),('graphic',list(f.GraphicalItems())),('field',list(f.GetFields()))]:
        for i,a in enumerate(objects):a.SetUuid(ident(r['ref'],prefix+str(i)))
    return f
def apply(board,items,rows=None):
    if rows is None:rows=json.loads((H/'a35-placement-parts.json').read_text())
    refs={a['ref'] for a in items}
    for r in rows:
        assert r['ref'] not in refs;refs.add(r['ref']);f=load_part(board,r);board.Add(f)
        a={k:r[k] for k in ('ref','value','x','y','w','d','h','side','rot','group','pattern')}
        a['pads']=len(list(f.Pads()));items.append(a)
    return board
if __name__=='__main__':
    for path,data in library_files().items():
        (H/path).write_text(data)
