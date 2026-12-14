from pathlib import Path
P=Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02")
for n in ["PG-03_Solar_Eje_R02","PG-04_Planeta_R02","PG-05_Corona_R02"]:
    d=app.Documents.Open(str(P/(n+".ipt")),False)
    c=d.ComponentDefinition
    print(n,[ (p.Name,p.Expression) for p in c.Parameters if p.Name in("da_b","d1","d0","d2") or p.Name.startswith("da_b")])
    print([ (f.Name,) for f in c.Features][:20])
    for p in c.Parameters:
        if "b" == p.Name[-1:] or "width" in p.Name.lower(): print("  ",p.Name,p.Expression)
    print(len(list(c.Parameters)))
