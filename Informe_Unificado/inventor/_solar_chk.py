P = r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02\PG-03_Solar_Eje_R02.ipt"
d = app.Documents.Open(P, False)
cd = d.ComponentDefinition
for fc in cd.Features.Item("Chavetero 6x22").Faces:
    bb = fc.Evaluator.RangeBox
    print(fc.SurfaceType, [round(x*10,2) for x in (bb.MinPoint.X,bb.MinPoint.Y,bb.MinPoint.Z,bb.MaxPoint.X,bb.MaxPoint.Y,bb.MaxPoint.Z)])
for fc in cd.Features.Item("Ranuras DIN 471").Faces:
    if fc.SurfaceType == 5891: print("ranura r", round(fc.Geometry.Radius*10,2), round(fc.Evaluator.RangeBox.MinPoint.Z*10,2))
print(cd.MassProperties.Mass)
d.Close(True)
