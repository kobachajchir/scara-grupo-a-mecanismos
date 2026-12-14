P = r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02"
d = app.Documents.Open(P + r"\PG-00_Planetario_R02.iam", False)
for o in d.ComponentDefinition.Occurrences:
    if o.Name.startswith(("Corona","Planeta 1","Solar")): print(o.Name, o.Definition.Document.FullFileName)
