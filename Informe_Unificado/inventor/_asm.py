from pathlib import Path
P=Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02")
d=app.Documents.Open(str(P/"PG-00_Planetario_R02.iam"),False)
for o in d.ComponentDefinition.Occurrences:
    m=o.Transformation; print(o.Name,round(m.Cell(1,4)*10,2),round(m.Cell(2,4)*10,2),round(m.Cell(3,4)*10,2),flush=True)
pin=app.Documents.Open(str(P/"PG-07_Perno_Planeta_R02.ipt"),False)
for f in pin.ComponentDefinition.Features: print(f.Name, f.Definition.Distance.Expression)
c=pin.ComponentDefinition; b=c.RangeBox; print(b.MinPoint.Z*10,b.MaxPoint.Z*10)
