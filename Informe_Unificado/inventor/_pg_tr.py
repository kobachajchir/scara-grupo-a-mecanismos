P = r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02"
d = app.Documents.Open(P + r"\PG-00_Planetario_R02.iam", False)
for o in d.ComponentDefinition.Occurrences:
    m = o.Transformation
    r = [[round(m.Cell(i,j),3) for j in range(1,5)] for i in range(1,4)]
    print(o.Name, o.Definition.Document.DisplayName, o.Grounded, r)
print(d.ComponentDefinition.Constraints.Count)
