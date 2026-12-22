"""SM128-L50 exterior only. FreeCAD 1.0 + NumPy/SciPy, dimensions in mm."""
import argparse
import json
import struct
from pathlib import Path
import FreeCAD as App
import Part, Import
import numpy as np
import sys
ROOT=Path(__file__).resolve().parent
if (ROOT/'outline').is_dir():
    from outline import g4
else:
    sys.path.insert(0,str(ROOT.parents[2]/'mac-enclosure-profiles'/'source'))
    from print_models import g4

V=App.Vector

def rotate(xy, turn):
    x,y=xy
    return [(x,y),(y,-x),(-x,-y),(-y,x)][turn]

def make_profile(offset, width):
    sc=width/127.
    _,s,report=g4.transition_definition('mac-mini',offset/sc)
    poles=np.asarray(s.c)*sc
    knots,mults=np.unique(s.t,return_counts=True)
    def edge(xys):
        curve=Part.BSplineCurve()
        curve.buildFromPolesMultsKnots([V(*p,0) for p in xys],mults.tolist(),knots.tolist(),False,s.k)
        return curve.toShape()
    edges=[]
    for k in range(4):
        first=[rotate(p,k) for p in poles]
        second=[rotate(p[::-1],k) for p in poles[::-1]]
        edges.extend((edge(first),edge(second),
            Part.makeLine(V(*second[-1],0),V(*rotate(poles[0],(k+1)%4),0))))
    wire=Part.Wire(edges)
    assert wire.isClosed() and wire.isValid() and len(wire.Edges)==12
    return wire, report

def main():
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    a=p.parse_args()
    out=a.out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    source_repo=ROOT.parents[2] if len(ROOT.parents)>=3 else ROOT
    config=ROOT/'design.json' if (ROOT/'design.json').is_file() else source_repo/'design.json'
    baseline=ROOT/'geometry.json' if (ROOT/'geometry.json').is_file() else source_repo/'mechanical'/'geometry.json'
    data=json.loads(config.read_text())
    geom=json.loads(baseline.read_text())
    w,d,h=data['outer_mm']; wall=data['shell_wall_mm']
    assert w==d==128 and h==50 and wall==2
    outer,ofit=make_profile(0,w); inner,ifit=make_profile(wall,w)
    qaref={}
    # A 2D boundary polyline readback: point to actual FreeCAD wire, not to its samples.
    for key,wire in [('outer',outer),('inner',inner)]:
        dif=[wire.distToShape(Part.Vertex(V(x,y,0)))[0] for x,y in geom[key]]
        qaref[key]=max(dif)
        assert max(dif)<.001,(key,max(dif))
    # Direct nearest normal spacing at 33 points on each native outer edge.
    distances=[inner.distToShape(Part.Vertex(e.valueAt(float(u))))[0]
        for e in outer.Edges for u in np.linspace(e.FirstParameter,e.LastParameter,33)]
    assert max(abs(v-wall) for v in distances)<.0001
    doc=App.newDocument('SM128_L50')
    doc.Label='Storage Mini SM128-L50 exterior'
    dim=doc.addObject('App::FeaturePython','Envelope')
    for key,val in [('Height',h),('Bottom',wall),('Lid',wall),('Wall',wall),('AcrossFlats',w)]:
        dim.addProperty('App::PropertyLength',key,'Envelope')
        setattr(dim,key,val)
        if key in ('Wall','AcrossFlats'):dim.setEditorMode(key,1)
    def feature(key,label,shape):
        f=doc.addObject('Part::Feature',key);f.Label=label;f.Shape=shape;return f
    outside=feature('OuterProfile','128 mm G4 outer profile',outer)
    inside=feature('InnerProfile','2 mm inward normal offset',inner)
    def extrusion(key,label,base,length,z=None):
        f=doc.addObject('Part::Extrusion',key)
        f.Label=label;f.Base=base;f.DirMode='Custom';f.Dir=V(0,0,1);f.Solid=True
        f.setExpression('LengthFwd',length)
        if z:f.setExpression('Placement.Base.z',z)
        return f
    blank=extrusion('BodyBlank','Closed bottom and wall blank',outside,'Envelope.Height')
    void=extrusion('CavityCut','Inner cavity tool',inside,'Envelope.Height - Envelope.Bottom + 1 mm','Envelope.Bottom')
    body=doc.addObject('Part::Cut','LowerHousing')
    body.Label='Lower housing';body.Base=blank;body.Tool=void;body.Refine=True
    lid=extrusion('TopLid','Inset aluminum top plate - G4 inner profile',inside,'Envelope.Lid','Envelope.Height - Envelope.Lid')
    doc.recompute()
    bd,tp=body.Shape,lid.Shape
    for obj in (outside,inside,blank,void): obj.Visibility=False
    for obj in (body,lid):obj.Visibility=True
    compound=Part.Compound([bd,tp])
    assert all(s.isValid() and s.isClosed() for s in (bd,tp)) and len(compound.Solids)==2
    def bb(s):
        b=s.BoundBox
        return [b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax]
    target=[-64,64,-64,64,0,50]
    assert max(abs(v-u) for v,u in zip(bb(compound),target))<.0001
    overlap=bd.common(tp).Volume
    assert abs(overlap)<.0001
    assert len(bd.slice(V(0,0,1),1))==1 and len(bd.slice(V(0,0,1),23))==2
    assert not bd.isInside(V(0,0,2.1),1e-7,False) and bd.isInside(V(0,0,1.9),1e-7,False)
    assert not bd.isInside(V(61.999,0,25),1e-7,False) and bd.isInside(V(62.001,0,25),1e-7,False)
    assert tp.isInside(V(0,0,49),1e-7,False)
    assert not tp.isInside(V(62.001,0,49),1e-7,False)
    assert bd.isInside(V(62.001,0,49),1e-7,False)
    assert max(abs(v-u) for v,u in zip(bb(tp),[-62,62,-62,62,48,50]))<.0001
    doc.recompute()
    fc=out/'SM128-L50-enclosure.FCStd';doc.saveAs(str(fc))
    for name,objs,solids,shape in [
        ('lower-housing',[body],1,bd),('top-lid',[lid],1,tp.translated(V(0,0,-48))),('enclosure',[body,lid],2,compound)
    ]:
        step=out/f'SM128-L50-{name}.step'
        Import.export(objs,str(step))
        s=Part.read(str(step))
        assert len(s.Solids)==solids and s.isValid()
        print(name, s.Volume, shape.Volume,bb(s),bb(shape),flush=True)
        assert abs(s.Volume-shape.Volume)<.001 and max(abs(v-u) for v,u in zip(bb(s),bb(shape)))<.0001
    # Optional printable mesh view of the same two solids, positioned separately.
    import MeshPart
    meshes={}
    for key,shape in [('lower-housing',bd),('top-lid',tp.translated(V(0,0,-48)))]:
        mesh=MeshPart.meshFromShape(Shape=shape, LinearDeflection=.03, AngularDeflection=.14, Relative=False)
        assert mesh.isSolid() and mesh.CountFacets>60
        pts,facets=mesh.Topology
        with (out/f'SM128-L50-{key}.stl').open('wb') as f:
            f.write(b'SM128-L50; millimeters'.ljust(80,b' '))
            f.write(struct.pack('<I',len(facets)))
            for a,b,c in facets:
                v0,v1,v2=pts[a],pts[b],pts[c]
                normal=(v1-v0).cross(v2-v0)
                normal.normalize()
                f.write(struct.pack('<12fH',*normal,*v0,*v1,*v2,0))
        meshes[key]={'points':[list(v) for v in pts],'triangles':[list(f) for f in facets]}
    (out/'.mesh.json').write_text(json.dumps(meshes))
    sections={}
    for key,wire in [('outer',outer),('inner',inner)]:
        edges=[]
        for e in wire.Edges:
            points=e.discretize(Deflection=.006)
            edges.append([list(v) for v in points])
        sections[key]=edges
    (out/'.profiles.json').write_text(json.dumps(sections))
    votes=[{'kind':e.Curve.__class__.__name__,'degree':getattr(e.Curve,'Degree',1)} for e in outer.Edges]
    data={'design_mm':[w,d,h],'inset_top_plate_mm':[124,124,2],'top_plate_bounds_mm':bb(tp),
          'lid_nominal_inner_edge_offset_mm':wall,'lid_nominal_radial_clearance_mm':0,'bottom_top_wall_mm':[2,2,2],'cavity_mm':[124,124,46],
          'step_solids':{'lower_housing':1,'top_lid':1,'enclosure':2},'bounds_mm':bb(compound),
          'volumes_mm3':dict(body=bd.Volume,cover=tp.Volume),'intersection_mm3':overlap,
          'profile_reference_max_distance_mm':qaref,'wall_native_edge_samples':len(distances),
          'wall_sample_min_max_mm':[min(distances),max(distances)],'outer_edges':votes,
          'outer_fit':ofit['fit_to_analytic_offset'],'inner_fit':ifit['fit_to_analytic_offset']}
    App.closeDocument(doc.Name)
    new=App.openDocument(str(fc));new.recompute()
    for key,target in [('LowerHousing',data['volumes_mm3']['body']),('TopLid',data['volumes_mm3']['cover'])]:
        s=new.getObject(key).Shape;assert s.isValid() and len(s.Solids)==1 and abs(s.Volume-target)<.001
    App.closeDocument(new.Name)
    data['freecad_native_reopen_valid']=True
    (out/'validation.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:data[k] for k in ('bounds_mm','volumes_mm3','wall_sample_min_max_mm','profile_reference_max_distance_mm')},indent=2))

if __name__=='__main__':main()
