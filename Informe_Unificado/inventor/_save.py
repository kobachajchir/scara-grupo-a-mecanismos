from pathlib import Path
P=Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02")
for n in ["PG-03_Solar_Eje_R02","PG-04_Planeta_R02","PG-05_Corona_R02"]:
    d=app.Documents.Open(str(P/(n+".ipt")),False)
    print(n,d.ComponentDefinition.Parameters.Item("da_b").Expression,d.Dirty,flush=True)
    d.Save()
