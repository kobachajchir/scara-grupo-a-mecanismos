from pathlib import Path
P=Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02")
for n in ["PG-03_Solar_Eje_R02","PG-04_Planeta_R02","PG-05_Corona_R02"]:
    d=app.Documents.Open(str(P/(n+".ipt")),False)
    c=d.ComponentDefinition
    def zr():
        b=c.RangeBox; return round((b.MinPoint.Z)*10,2),round(b.MaxPoint.Z*10,2)
    print(n,"antes",zr(),flush=True)
    c.Parameters.Item("da_b").Expression="90 mm"
    d.Update()
    print(n,"despues",zr(),c.Parameters.Item("da_b").Expression,"vol",round(c.MassProperties.Volume,1),flush=True)
