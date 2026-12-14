from pathlib import Path
P = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02")
d = app.Documents.Open(str(P / "PG-07_Perno_Planeta_R02.ipt"), False); cd = d.ComponentDefinition
f = cd.Features.Item("Espiga inferior")
f.Definition.Extent.Distance.Expression = "2 mm"
d.Update(); d.Save2(True)
b = cd.SurfaceBodies(1).RangeBox; print("perno z", round(b.MinPoint.Z*10,2), round(b.MaxPoint.Z*10,2))
a = app.Documents.Open(str(P / "PG-00_Planetario_R02.iam"), False)
a.Update(); a.Save2(True)
oc1 = app.TransientObjects.CreateObjectCollection(); oc2 = app.TransientObjects.CreateObjectCollection()
for o in a.ComponentDefinition.Occurrences:
    (oc1 if o.Name.startswith(("Tapa", "Puente", "Perno")) else oc2).Add(o)
res = a.ComponentDefinition.AnalyzeInterference(oc1, oc2)
print("interferencias:", res.Count)
for o in a.ComponentDefinition.Occurrences:
    if o.Name.startswith(("Tapa","Puente")):
        b = o.RangeBox; print(o.Name, [round(x*10,1) for x in (b.MinPoint.X,b.MinPoint.Y,b.MinPoint.Z,b.MaxPoint.X,b.MaxPoint.Y,b.MaxPoint.Z)], o.Definition.MassProperties.Mass)
