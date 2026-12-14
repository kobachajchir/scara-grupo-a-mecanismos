P = r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02\PG-03_Solar_Eje_R02.ipt"
d = app.Documents.Open(P, False)
cd = d.ComponentDefinition
for f in cd.Features:
    try:
        ed = f.Definition.Extent
        print(f.Name, f.Operation, ed.Type, getattr(ed,'Distance',None) and ed.Distance.Expression, f.Definition.Profile.Parent.Name, f.Definition.Profile.Parent.PlanarEntity.Name if hasattr(f.Definition.Profile.Parent.PlanarEntity,'Name') else '')
        sk = f.Definition.Profile.Parent
        for c in sk.SketchCircles: print("   circle r", c.Radius*10, c.CenterSketchPoint.Geometry.X*10, c.CenterSketchPoint.Geometry.Y*10)
        print("   sketch origin z", sk.OriginPointGeometry.Z*10 if hasattr(sk,'OriginPointGeometry') else None)
    except Exception as e: print(f.Name, "err", e)
for p in cd.Parameters.ModelParameters: print(p.Name, p.Expression)
d.Close(True)
