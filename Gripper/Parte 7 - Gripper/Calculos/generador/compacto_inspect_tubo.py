exec(compile(open(__file__.replace('compacto_inspect_tubo.py','compacto_common.py'),encoding='utf-8').read(),'compacto_common.py','exec'))
d=app.Documents.ItemByName(str(OUT/'Manguera_PU_6x4.ipt'))
s=d.ComponentDefinition.Sketches.Item(d.ComponentDefinition.Sketches.Count)
for i in range(1,s.SketchLines.Count+1):
 e=s.SketchLines.Item(i);print('LINE',i,e.StartSketchPoint.Geometry.X,e.StartSketchPoint.Geometry.Y,e.EndSketchPoint.Geometry.X,e.EndSketchPoint.Geometry.Y)
for i in range(1,s.SketchArcs.Count+1):
 e=s.SketchArcs.Item(i);print('ARC',i,e.StartSketchPoint.Geometry.X,e.StartSketchPoint.Geometry.Y,e.EndSketchPoint.Geometry.X,e.EndSketchPoint.Geometry.Y,e.CenterSketchPoint.Geometry.X,e.CenterSketchPoint.Geometry.Y)
