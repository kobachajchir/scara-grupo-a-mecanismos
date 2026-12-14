P = r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02\PG-03_Solar_Eje_R02.ipt"
d = app.Documents.Open(P, False)
cd = d.ComponentDefinition
b = cd.SurfaceBodies(1).RangeBox
print("range", [round(x*10,2) for x in (b.MinPoint.X,b.MinPoint.Y,b.MinPoint.Z,b.MaxPoint.X,b.MaxPoint.Y,b.MaxPoint.Z)])
for f in cd.Features: print("feat", f.Name, f.Type)
cyl=set()
for fc in cd.SurfaceBodies(1).Faces:
    if fc.SurfaceType == 5891:  # cylinder
        r = fc.Geometry.Radius*10
        bb = fc.Evaluator.RangeBox
        cyl.add((round(r,3), round(bb.MinPoint.Z*10,2), round(bb.MaxPoint.Z*10,2)))
for c in sorted(cyl, key=lambda t:t[1]): print("cyl r,z0,z1", c)
print("mass", cd.MassProperties.Mass, d.PropertySets.Item("Design Tracking Properties").Item("Material").Value)
for p in cd.Parameters.UserParameters: print(p.Name, p.Expression)
d.Close(True)
