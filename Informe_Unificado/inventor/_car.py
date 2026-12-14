from pathlib import Path
P=Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02")
asm=app.Documents.Open(str(P/"PG-00_Planetario_R02.iam"),False)
for o in asm.ComponentDefinition.Occurrences:
    if o.Name.startswith("NA6902"): o.Name=o.Name.replace("NA6902-XL","NA6903")
asm.Save()
c=app.Documents.Open(str(P/"PG-06_Porta_Planetas_R02.ipt"),False)
cd=c.ComponentDefinition
for f in cd.Features: print("F",f.Name,type(f).__name__)
for s in cd.Sketches:
    for k in s.SketchCircles: print(s.Name,round(k.Radius*10,2),round(k.CenterSketchPoint.Geometry.X*10,1),round(k.CenterSketchPoint.Geometry.Y*10,1))
print([ (p.Name,p.Expression) for p in cd.Parameters][:20])
