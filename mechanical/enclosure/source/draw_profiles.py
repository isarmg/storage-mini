"""Export editable native 7th-degree DXF paths and a dimensioned SVG."""
import argparse,json
from pathlib import Path
import ezdxf,numpy as np
import sys
ROOT=Path(__file__).resolve().parent
if (ROOT/'outline').is_dir():
    from outline import g4
else:
    sys.path.insert(0,str(ROOT.parents[2]/'mac-enclosure-profiles'/'source'))
    from print_models import g4

def rotate(xy, turn):
    x,y=xy
    return [(x,y),(y,-x),(-x,-y),(-y,x)][turn]

def main():
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();d=a.out
    cad=ezdxf.new('R2010');cad.units=4;ms=cad.modelspace()
    for key,off,color in [('OUTER_G4',0,7),('INNER_OFFSET_2MM',2,5)]:
        cad.layers.new(key,dxfattribs={'color':color})
        _,s,_=g4.transition_definition('mac-mini',off*127/128)
        poles=np.asarray(s.c)*(128/127)
        for k in range(4):
            x=[(*rotate(p,k),0) for p in poles]
            y=[(*rotate(p[::-1],k),0) for p in poles[::-1]]
            for pts in (x,y):
                ms.add_open_spline(pts,degree=int(s.k),knots=s.t.tolist(),dxfattribs={'layer':key})
            ms.add_line(y[-1],(*rotate(poles[0],(k+1)%4),0),dxfattribs={'layer':key})
    path=d/'SM128-L50-profiles.dxf';cad.saveas(path)
    back=ezdxf.readfile(path);assert not back.audit().errors and back.units==4
    for key in ('OUTER_G4','INNER_OFFSET_2MM'):
        got=[e for e in back.modelspace() if e.dxf.layer==key]
        assert len(got)==12 and sum(e.dxftype()=='SPLINE' and e.dxf.degree==7 for e in got)==8
        for i,ent in enumerate(got):
            def ends(e):
                return (np.array(e.control_points[0]),np.array(e.control_points[-1])) if e.dxftype()=='SPLINE' else (np.array(e.dxf.start),np.array(e.dxf.end))
            assert np.linalg.norm(ends(ent)[1]-ends(got[(i+1)%len(got)])[0])<1e-7
    # Isolate the actual cut contour for the single aluminum top plate.
    for e in list(ms):
        if e.dxf.layer!='INNER_OFFSET_2MM':ms.delete_entity(e)
    lid_path=d/'SM128-L50-top-lid.dxf';cad.saveas(lid_path)
    lid_back=ezdxf.readfile(lid_path)
    assert lid_back.units==4 and not lid_back.audit().errors
    assert len(lid_back.modelspace())==12 and all(
        e.dxf.layer=='INNER_OFFSET_2MM' for e in lid_back.modelspace())
    profiles=json.loads((d/'.profiles.json').read_text())
    def sample(key):
        xy=[]
        for p in profiles[key]:xy.extend(p)
        return 'M '+' L '.join(f'{207+2.18*x:.3f} {258-2.18*y:.3f}' for x,y,_ in xy)+' Z'
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="545" viewBox="0 0 1000 545">',
    '<defs><marker id="a" viewBox="0 0 8 8" refX="4" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0,0 L 8,4 L 0,8 Z" fill="#3b6577"/></marker></defs>',
    '<rect width="1000" height="545" fill="#f3f7f9"/><rect x="20" y="18" width="960" height="509" rx="22" fill="white"/>',
    '<g font-family="Noto Sans CJK SC, sans-serif" fill="#172f3e">',
    '<text x="50" y="62" font-size="29" font-weight="bold">Storage Mini · 128 mm 外壳</text>',
    '<text x="52" y="88" font-size="14" fill="#4c6775">SM128-L50　/　尺寸单位：mm　/　外壳毛坯，未开接口</text>',
    '<text x="66" y="118" font-size="16" font-weight="bold">俯视轮廓</text>',
    f'<path d="{sample("outer")}" fill="#bbd2dc" stroke="#294755" stroke-width="1.65"/>',
    f'<path d="{sample("inner")}" fill="#f7fbfc" stroke="#278476" stroke-width="1.35"/>',
    '<path d="M57 258 H355 M207 112 V406" stroke="#9aafb6" stroke-dasharray="5 4"/>',
    '<path d="M67.48 295 V429 M346.52 295 V429 M67.48 422 H346.52" fill="none" stroke="#3b6577" stroke-width="1"/>',
    '<path d="M68 422 H346" stroke="#3b6577" marker-start="url(#a)" marker-end="url(#a)"/>',
    '<text x="207" y="414" font-size="15" text-anchor="middle" fill="#234b62">128</text>',
    '<path d="M73 196 L101 175 H169" fill="none" stroke="#278476"/>',
    '<text x="107" y="168" font-size="13" fill="#278476">内轮廓：顶板每边内收 2</text>',
    '<text x="475" y="118" font-size="16" font-weight="bold">中心竖向剖面</text>',
    '<rect x="478" y="210" width="358.4" height="140" fill="#eef5f8"/>',
    '<path d="M478 210 H483.6 V344.4 H830.8 V210 H836.4 V350 H478 Z" fill="#9db6c4" stroke="#385768" stroke-width="1.5"/>',
    '<rect x="483.6" y="210" width="347.2" height="5.6" fill="#dcab6d" stroke="#715e48" stroke-width="1.2"/>',
    '<path d="M836 210 H902 M836 350 H902 M895 212 V348" stroke="#3b6577" fill="none"/>',
    '<path d="M895 212 V348" stroke="#3b6577" marker-start="url(#a)" marker-end="url(#a)"/>',
    '<text x="914" y="286" font-size="15" fill="#234b62">50</text>',
    '<path d="M842 217 H864 M842 344 H864 M857 218 V343" stroke="#3b6577" fill="none"/>',
    '<path d="M857 218 V343" stroke="#3b6577" marker-start="url(#a)" marker-end="url(#a)"/>',
    '<text x="864" y="286" font-size="14" fill="#234b62">46</text>',
    '<path d="M655 210 V182 H697 M623 349 V378 H688" fill="none" stroke="#3b6577"/>',
    '<text x="702" y="187" font-size="14">内嵌铝顶板 124 × 124 × 2</text><text x="694" y="383" font-size="14">底壳底板 2</text>',
    '<text x="658" y="280" font-size="16" text-anchor="middle">中央内宽 124</text>',
    '<text x="657" y="304" font-size="13" text-anchor="middle" fill="#597581">侧壁 2 · 净高 46</text>',
    '<path d="M49 464 H950" stroke="#d4e2e8"/>',
    '<text x="51" y="488" font-size="14" fill="#4c6775">连续 G4 平面曲线 · 内嵌顶板与内轮廓同形 · 名义零间隙 · 不加台阶，固定方式和加工间隙另定</text>',
    '</g></svg>']
    (d/'SM128-L50-dimensions.svg').write_text('\n'.join(s)+'\n')
if __name__=='__main__':main()
