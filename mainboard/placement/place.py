"""Place known parts and supplier land patterns on the locked outline, without routing."""
from pathlib import Path
import argparse
import json
import tempfile
import pcbnew as p
from power_control import place_power_control

HERE=Path(__file__).resolve().parent
BASE_NAME='PD6-386H-host-mechanical.kicad_pcb'
LIB_ROOT=Path('/usr/share/kicad/footprints')

def mm(v): return p.FromMM(v)
def v(x,y): return p.VECTOR2I(mm(x),mm(y))

def rect(parent,x0,y0,x1,y1,layer,width=.12):
    s=p.PCB_SHAPE(parent)
    s.SetShape(p.SHAPE_T_RECT)
    s.SetStart(v(x0,y0));s.SetEnd(v(x1,y1));s.SetLayer(layer);s.SetWidth(mm(width))
    parent.Add(s)

def pad(f,num,x,y,w,h,ep=False):
    q=p.PAD(f)
    q.SetNumber(str(num));q.SetPosition(v(x,y));q.SetSize(v(w,h))
    q.SetShape(p.PAD_SHAPE_ROUNDRECT);q.SetRoundRectRadiusRatio(min(.25,.05/min(w,h)))
    q.SetAttribute(p.PAD_ATTRIB_SMD)
    ll=p.LSET()
    for l in [p.F_Cu,p.F_Mask] if ep else [p.F_Cu,p.F_Mask,p.F_Paste]: ll.AddLayer(l)
    q.SetLayerSet(ll)
    f.Add(q)
    return q

def fp_base(board,name,body,holding=False,courtyard_envelope=None):
    w,h=body
    f=p.FOOTPRINT(board)
    f.SetFPID(p.LIB_ID('StorageMini_Placement',name))
    f.SetAttributes((p.FP_EXCLUDE_FROM_BOM|p.FP_EXCLUDE_FROM_POS_FILES) if holding else p.FP_SMD)
    rect(f,-w/2,-h/2,w/2,h/2,p.F_Fab)
    cw,ch=courtyard_envelope or body
    rect(f,-cw/2-.25,-ch/2-.25,cw/2+.25,ch/2+.25,p.F_CrtYd,.05)
    if not holding:
        # Pin-1 locator is on Fab, not a new signal or copper element.
        s=p.PCB_SHAPE(f);s.SetShape(p.SHAPE_T_SEGMENT);s.SetStart(v(-w/2,-h/2+.45))
        s.SetEnd(v(-w/2+.45,-h/2));s.SetLayer(p.F_Fab);s.SetWidth(mm(.10));f.Add(s)
    return f

def qfn(board,name,w,h,nx,ny,pitch,cx,cy,lead,across,epx,epy,
        horizontal_pitch=None):
    f=fp_base(board,name,(w,h))
    n=1
    # Numeration matches the manufacturer EXAMPLE BOARD LAYOUT top view.
    gx=[(i-(nx-1)/2)*(horizontal_pitch or pitch) for i in range(nx)]
    gy=[(i-(ny-1)/2)*pitch for i in range(ny)]
    for x, vals in [(-cx,gy)]:
        for y in vals:
            pad(f,n,x,y,lead,across);n+=1
    for x in gx:
        pad(f,n,x,cy,across,lead);n+=1
    for y in reversed(gy):
        pad(f,n,cx,y,lead,across);n+=1
    for x in reversed(gx):
        pad(f,n,x,-cy,across,lead);n+=1
    pad(f,n,0,0,epx,epy,ep=True)
    return f

def rgy(board):
    f=fp_base(board,'TI_RGY0024F',(3.5,5.5))
    pad(f,1,-.75,-2.65,.25,.60)
    for i in range(10): pad(f,2+i,-1.65,-2.25+.5*i,.60,.25)
    for num,x in [(12,-.75),(13,.75)]: pad(f,num,x,2.65,.25,.60)
    for i in range(10): pad(f,14+i,1.65,2.25-.5*i,.60,.25)
    pad(f,24,.75,-2.65,.25,.60)
    pad(f,25,0,0,2.1,4.1,ep=True)
    return f

def rpw(board):
    # TI has four L-shaped contacts. The same pin number is kept on both
    # overlapping land primitives; stencil-specific paste is deferred.
    f=fp_base(board,'TI_RPW0010A',(2,2))
    for i,y in enumerate((-.70,-.225,.225,.70)):
        pad(f,i+1,-.90,y,.60,.30 if i in (0,3) else .25,ep=True)
        pad(f,10-i,.90,y,.60,.30 if i in (0,3) else .25,ep=True)
    for num,x,y in [(1,-.725,-.875),(4,-.725,.875),(7,.725,.875),(10,.725,-.875)]:
        pad(f,num,x,y,.25,.65,ep=True)
    for num,x in [(5,-.25),(6,.25)]: pad(f,num,x,0,.30,2.40,ep=True)
    return f

def get_std(lib,part):
    lib,part=str(lib),str(part)
    f=p.FootprintLoad(str(LIB_ROOT/(lib+'.pretty')),part)
    if f is None: raise ValueError(f'{lib}:{part} missing')
    f.SetFPID(p.LIB_ID(lib,part))
    return f

def model(f,name):
    f.Models().clear()
    info=p.FP_3DMODEL()
    info.m_Filename='${KIPRJMOD}/models/'+name+'.step'
    f.Add3DModel(info)

def generate(args):
    # The pinned outline has one graphic per line. Strip only non-edge
    # graphics on the placement copy; do not call SWIG BOARD.Remove on
    # parent-owned legacy drawing proxies.
    source=args.base.read_text()
    rows=source.splitlines()
    old=[line for line in rows if line.lstrip().startswith('(gr_')]
    assert old and all('(layer "' in line and line.rstrip().endswith(')') for line in old)
    clean='\n'.join(line for line in rows if not line.lstrip().startswith('(gr_')
                     or '(layer "Edge.Cuts")' in line)+'\n'
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'base.kicad_pcb'
        path.write_text(clean)
        board=p.LoadBoard(str(path))
    assert len(list(board.GetTracks()))==0 and len(list(board.GetFootprints()))==0
    outline=sorted((round(p.ToMM(s.GetStart())[0],6),round(p.ToMM(s.GetStart())[1],6),
                    round(p.ToMM(s.GetEnd())[0],6),round(p.ToMM(s.GetEnd())[1],6))
                   for s in board.GetDrawings() if s.GetLayer()==p.Edge_Cuts)
    # This comparative study uses actual board edge plus named physical
    # components; remove old generic repeated boxes from this copy alone.
    out=[]
    occupancy=[]
    def put(f,ref,val,x,y,kind,mdl,body,angle=0):
        f.SetReference(ref);f.SetValue(val);f.SetPosition(v(x,y))
        if angle: f.SetOrientationDegrees(angle)
        f.Reference().SetVisible(False);f.Value().SetVisible(False)
        model(f,mdl);board.Add(f)
        nums={q.GetNumber():q for q in f.Pads()}
        for q in f.Pads():
            assert q.GetNetCode()==0
        row=dict(ref=ref, value=val, x_mm=x,y_mm=y,kind=kind,package_model=mdl,
                 electrical_pad_numbers=len(nums),copper_shapes=len(list(f.Pads())),
                 rotation_deg=angle,body_width_mm=body[0],body_length_mm=body[1])
        out.append(row);occupancy.append(row)
        return f
    for ref,value,x,y,body,mdl,why in [
        ('U_CPU','Intel Core Ultra 9 386H',90.,85.,(50,25),'386H-Intel-mechanical-envelope','mechanical OEM envelope, no ball map'),
        ('U_MEM_A','192Gbit x32 LPDDR5X candidate',66.,108.,(12.4,15),'memory-reserve','mechanical reserve, no locked package'),
        ('U_MEM_B','192Gbit x32 LPDDR5X candidate',82.,108.,(12.4,15),'memory-reserve','mechanical reserve, no locked package'),
        ('U_MEM_C','192Gbit x32 LPDDR5X candidate',98.,108.,(12.4,15),'memory-reserve','mechanical reserve, no locked package'),
        ('U_MEM_D','192Gbit x32 LPDDR5X candidate',114.,108.,(12.4,15),'memory-reserve','mechanical reserve, no locked package'),
        ('J_USB_L','vertical USB4/TB4 target',51.9,29.5,(4.1,6.),'rear-USB-C-reserve','mechanical reserve, no qualified connector'),
        ('J_USB_R','vertical 48 V EPR target',128.1,29.5,(4.1,6.),'rear-USB-C-reserve','mechanical reserve, no fitting connector'),
    ]:
        put(fp_base(board,mdl,body,True),ref,value,x,y,why,mdl,body)
    for i,y in enumerate((117.3,85.,52.7),1):
        for ref,x,b,m,k in [(f'J_UP{i}',34.,(3.,8.75),'upper-FPC-reserve','planned FPC receptacle envelope, no release pad'),
                            (f'J_LO{i}',146.,(3.1,15.),'lower-EDSFF-reserve','lower direct SMT seating reserve, no release pad')]:
            put(fp_base(board,m,b,True),ref,m,x,y,k,m,b)
    for ref,val,x,y,mdl,body,fp in [
        ('U4','TPS26750ARSMR',131.,42.,'TI_RSM0032B',(4.,4.),qfn(board,'TI_RSM0032B',4,4,8,8,.4,1.925,1.925,.55,.20,2.8,2.8)),
        ('U5','TPD4S480RUKR',132.5,35.75,'TI_RUK0020B',(3.,3.),qfn(board,'TI_RUK0020B',3,3,5,5,.4,1.4,1.4,.6,.2,1.7,1.7)),
        ('U6','BQ25756RRVR',124.,51.,'TI_RRV0036A',(5.,6.),qfn(board,'TI_RRV0036A',5,6,8,10,.5,2.4,2.9,.6,.25,3.6,4.6)),
        ('U8','LM5148RGYR',125.5,89.0,'TI_RGY0024F',(3.5,5.5),rgy(board)),
        ('U9','TPS26630RGER',110.,45.0,'TI_RGE0024H',(4.,4.),get_std('Package_DFN_QFN','Texas_RGE0024H_VQFN-24-1EP_4x4mm_P0.5mm_EP2.7x2.7mm')),
    ]:
        put(fp,ref,val,x,y,'manufacturer land-pattern study',mdl,body)
    # Six electrical bay-protection IC positions; L1 schematic is the reference,
    # the other five are placement candidates, not already-connected circuits.
    for i,(x,y) in enumerate(((40,117.3),(40,81.4),(40,52.7),(139.8,117.3),(139.8,85),(139.8,52.7)),1):
        put(rpw(board),f'U{20+i}','TPS259474LRPWR',x,y,'L1 schematic land-pattern' if i==1 else 'independent bay protection candidate', 'TI_RPW0010A',(2.,2.))
    # Reuse values and outline families of the verified EPR downstream coupon,
    # excluding its seven wiring/bench terminal footprints.
    cq=p.LoadBoard(str(args.coupon))
    for part in sorted(cq.GetFootprints(),key=lambda x:x.GetReference()):
        ref=part.GetReference()
        if ref.startswith(('R','C')):
            f=get_std(part.GetFPID().GetLibNickname(),part.GetFPID().GetLibItemName())
            pos=part.GetPosition()
            size='1206' if '1206' in str(part.GetFPID().GetLibItemName()) else '0603'
            b=(3.2,1.6) if size=='1206' else (1.6,.8)
            put(f,f'{ref[0]}{int(ref[1:])+100}',part.GetValue(),
                p.ToMM(pos.x)+60.,p.ToMM(pos.y)-5.,'EPR coupon passive',ref[0]+size,b,part.GetOrientationDegrees())
    passive=[
        ('R211','392k 0.1%',43.2,112.85),('R212','47.5k 0.1%',45.5,112.85),
        ('R213','453k 0.1%',47.8,112.85),('R214','47k 0.1%',50.1,112.85),
        ('R215','47k 0.1%',43.2,116.30),('R216','5.6k 0.1%',45.5,116.30),
        ('R217','750R 1%',47.8,116.30),('R218','127k 1%',50.1,116.30),
        ('C211','1uF 50V X7R',43.4,119.7),('C212','100nF 50V X7R',47.8,119.7),
        ('C213','3.3nF 50V C0G 5%',51.1,119.7),('C214','2.2nF 25V C0G 5%',43.5,123.1)]
    for ref,value,x,y in passive:
        c=ref[0];size='1206' if ref=='C211' else '0603'
        cs='Capacitor_SMD' if c=='C' else 'Resistor_SMD'
        n=f'{c}_{size}_'+('3216Metric' if size=='1206' else '1608Metric')
        put(get_std(cs,n),ref,value,x,y,'L1 schematic passive, package candidate',c+size,(3.2,1.6) if size=='1206' else (1.6,.8),90 if c=='R' else 0)
    # Physical placement from the existing L1 PERST and EPR reverse-block sheets.
    # Map source references to dedicated 3xx/4xx namespaces; do not duplicate L1 for other slots.
    reset='L1 PERST schematic'
    reverse='EPR reverse-block schematic'
    for ref, val, x, y, nominal, spec in [
        ('U301','TPS389001DSER',70,122,(1.5,1.5),('TI_DSE0006A',3,.5,1.2,.7,.25,.8)),
        ('U302','SN74LVC1G97DBVR',82,122,(1.6,2.9),('TI_DBV0006A',3,.95,2.6,1.1,.6,None)),
        ('U401','LM74700QDDFRQ1',113,61,(1.6,2.9),('TI_DDF0008A',4,.65,2.6,1.05,.45,None)),
    ]:
        name,n,pitch,cols,w,h,pad1=spec
        f=fp_base(board,name,nominal,courtyard_envelope=(max(nominal[0],cols+w+.05),max(nominal[1],(n-1)*pitch+h)))
        for k in range(n):
            yy=(k-(n-1)/2)*pitch
            pad(f,k+1,-cols/2,yy,pad1 if k==0 and pad1 else w,h)
            pad(f,2*n-k,cols/2,yy,w,h)
        put(f,ref,val,x,y,reset if ref.startswith('U3') else reverse,name,nominal)
    # The MOSFET shown in the source sheet is a bench candidate, not a released
    # power FET. Carry only its provisional package envelope, not tentative copper.
    put(fp_base(board,'EPR-FET-reserve',(5.15,6.0),True),'Q401','BSC052N08NS5',
        122,63,reverse+' MOSFET reserve','EPR-FET-reserve',(5.15,6.0))
    for ref,val,x,y,sz in [
        ('R321','8.66k 0.1%',65.5,120.5,'0603'),('R322','1.00k 0.1%',65.5,123,'0603'),
        ('R323','10k 1%',71.5,128.5,'0603'),('R324','4.7k 1%',76,120.5,'0603'),
        ('R325','4.7k 1%',76,123,'0603'),('R326','22R 1%',86.5,122,'0603'),
        ('C321','100nF C0G',69,126,'0603'),('C322','100nF C0G',74,126,'0603'),
        ('C323','100nF bypass',70,118.5,'0603'),('C324','100nF bypass',82,118.5,'0603'),
        ('C401','220n 100V X7R',108,59.5,'1206'),('C402','220n 50V X7R',113,65.5,'0805'),
        ('C403','1u 100V X7R',122,69,'1206'),
    ]:
        c=ref[0]
        metric, dims={'0603':('1608',(1.6,.8)), '0805':('2012',(2.,1.25)), '1206':('3216',(3.2,1.6))}[sz]
        lib='Resistor_SMD' if c=='R' else 'Capacitor_SMD'
        put(get_std(lib,f'{c}_{sz}_{metric}Metric'),ref,val,x,y,
            (reset if ref[1]=='3' else reverse)+' passive candidate',c+sz,dims)
    place_power_control(board,put,fp_base,pad,qfn,rgy,get_std,p)
    # Physical annotation only. No connectors or working routes are implied.
    for text,x,y,size in [('STORAGE MINI / 386H',83,133,1.4),('PLACEMENT STUDY / NO ROUTING',83,136,.9),
                          ('386H',90,70.8,.9),('EPR INPUT',110,37,.85),
                          ('SYS BUCK',121,93.5,.85),('SSD BUCK',91,42.3,.85),('PCIe CLOCK',71,64.5,.85),('EC',54,83.1,.85),('BATTERY',124,56.0,.85),('L1 RESET',76,129.5,.85),('EPR REVERSE BLOCK',108,69.7,.85)]:
        t=p.PCB_TEXT(board);t.SetText(text);t.SetLayer(p.F_SilkS);t.SetPosition(v(x,y))
        t.SetTextSize(v(size,size));t.SetTextThickness(mm(max(.11,size*.13)));board.Add(t)
    assert not list(board.GetTracks())
    assert len({r['ref'] for r in out})==len(out)
    assert all(not r['electrical_pad_numbers'] for r in out if 'reserve' in r['kind'] or r['ref']=='U_CPU')
    args.out.parent.mkdir(parents=True,exist_ok=True)
    p.SaveBoard(str(args.out),board)
    reopened=p.LoadBoard(str(args.out))
    outline2=sorted((round(p.ToMM(s.GetStart())[0],6),round(p.ToMM(s.GetStart())[1],6),
                    round(p.ToMM(s.GetEnd())[0],6),round(p.ToMM(s.GetEnd())[1],6))
                   for s in reopened.GetDrawings() if s.GetLayer()==p.Edge_Cuts)
    assert outline2==outline and len(out)==len(list(reopened.GetFootprints()))
    assert not list(reopened.GetTracks()) and not list(reopened.Zones())
    actual={f.GetReference():f for f in reopened.GetFootprints()}
    for row in out:
        f=actual[row['ref']]
        assert len({q.GetNumber() for q in f.Pads()})==row['electrical_pad_numbers']
        assert all(q.GetNetCode()==0 for q in f.Pads())
        assert f.Models()[0].m_Filename.endswith('/'+row['package_model']+'.step')
    summary=dict(placement_only=True,routed_tracks=0,board_outline_segments=len(outline),
                 objects=len(out),with_electrical_pads=sum(r['electrical_pad_numbers']>0 for r in out),
                 electrical_pad_numbers=sum(r['electrical_pad_numbers'] for r in out),
                 copper_shapes=sum(r['copper_shapes'] for r in out), placements=sorted(out,key=lambda q:q['ref']))
    args.out.with_name('placement-audit.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
    print({k:v for k,v in summary.items() if k!='placements'},flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--base',type=Path,default=HERE.parent/BASE_NAME)
    ap.add_argument('--coupon',type=Path,default=HERE.parent/'epr_front/coupon/PD6-eFuse-coupon.kicad_pcb')
    ap.add_argument('--out',type=Path,default=HERE/'Storage-Mini-386H-placement.kicad_pcb')
    generate(ap.parse_args())
