P = r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Montaje_R01\SCARA_R01_Montaje_documental.iam"
d = app.Documents.Open(P, False)
for o in d.ComponentDefinition.Occurrences:
    m = o.Transformation; b = o.RangeBox
    print(o.Name, o.Definition.Document.FullFileName.split("\\")[-1], [[round(m.Cell(i,j),3) for j in range(1,5)] for i in range(1,4)], [round(x*10,1) for x in (b.MinPoint.X,b.MinPoint.Y,b.MinPoint.Z,b.MaxPoint.X,b.MaxPoint.Y,b.MaxPoint.Z)])
