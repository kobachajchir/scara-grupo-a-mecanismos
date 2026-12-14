P = r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02"
d = app.Documents.Open(P + r"\PG-00_Planetario_R02.iam", False)
for o in d.ComponentDefinition.Occurrences:
    b = o.RangeBox
    print(o.Name, [round(x*10,1) for x in (b.MinPoint.X,b.MinPoint.Y,b.MinPoint.Z,b.MaxPoint.X,b.MaxPoint.Y,b.MaxPoint.Z)])
for n in ("PG-05_Corona_R02.ipt", "PG-08_Caja_Centradora_R02.ipt", "PG-06_Porta_Planetas_R02.ipt", "PG-07_Perno_Planeta_R02.ipt"):
    p = app.Documents.Open(P + "\\" + n, False)
    cd = p.ComponentDefinition
    print("==", n, [f.Name for f in cd.Features])
    cyl = set()
    for fc in cd.SurfaceBodies(1).Faces:
        if fc.SurfaceType == 5891:
            bb = fc.Evaluator.RangeBox; c = fc.Geometry.BasePoint
            cyl.add((round(fc.Geometry.Radius*20,2), round(c.X*10,1), round(c.Y*10,1), round(bb.MinPoint.Z*10,1), round(bb.MaxPoint.Z*10,1)))
    for c in sorted(cyl)[:25]: print("  Ø,cx,cy,z0,z1", c)
