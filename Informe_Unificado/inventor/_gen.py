from pathlib import Path
P=Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02")
for pair in ("PG-01_Solar_Planeta","PG-02_Planeta_Corona"):
    for n in ("Engranaje recto11","Engranaje recto21"):
        d=app.Documents.Open(str(P/pair/"Design Accelerator"/(n+".ipt")),False)
        c=d.ComponentDefinition
        c.Parameters.Item("da_b").Expression="90 mm"; d.Update(); d.Save()
        print(pair,n,round(c.RangeBox.MaxPoint.Z*10,1),flush=True)
    a=app.Documents.Open(str(P/(pair+".iam")),False); a.Update(); a.Save(); print("asm",pair,flush=True)
