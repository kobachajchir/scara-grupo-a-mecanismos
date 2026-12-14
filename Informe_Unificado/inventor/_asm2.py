from pathlib import Path
P=Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02")
pin=app.Documents.Open(str(P/"PG-07_Perno_Planeta_R02.ipt"),False)
f=pin.ComponentDefinition.Features.Item(1)
e=f.Definition.Extent
print(e.Distance.Expression, e.Distance.Value*10)
e.Distance.Expression="103.1 mm"
pin.Update(); pin.Save()
b=pin.ComponentDefinition.RangeBox; print(b.MinPoint.Z*10,b.MaxPoint.Z*10)
d=app.Documents.Open(str(P/"PG-00_Planetario_R02.iam"),False)
occs=d.ComponentDefinition.Occurrences
bear=[o for o in occs if o.Name.startswith("NA6902")]
for i,o in enumerate(bear):
    m=o.Transformation; x,y=m.Cell(1,4),m.Cell(2,4)
    m.SetTranslation(tg.CreateVector(x,y,10.5/10)); o.Transformation=m
    for k in (1,2):
        n=occs.Add(o.Definition.Document.FullFileName, tg.CreateMatrix())
        mm=n.Transformation; mm.SetTranslation(tg.CreateVector(x,y,(10.5+23*k)/10)); n.Transformation=mm
        n.Name=f"NA6902-XL {i+1}.{k+1} - envolvente"; n.Grounded=True
d.Update(); d.Save()
print(len(list(occs)))
