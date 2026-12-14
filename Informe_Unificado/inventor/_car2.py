from pathlib import Path
P=Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02")
c=app.Documents.Open(str(P/"PG-06_Porta_Planetas_R02.ipt"),False)
c.ComponentDefinition.Parameters.Item("d4").Expression="17 mm"; c.Update(); c.Save()
print([round(k.Radius*10,2) for k in c.ComponentDefinition.Sketches.Item(2).SketchCircles])
a=app.Documents.Open(str(P/"PG-00_Planetario_R02.iam"),False); a.Update(); a.Save()
bb=a.ComponentDefinition.RangeBox; print([round(x*10,1) for x in (bb.MinPoint.Z,bb.MaxPoint.Z)])
