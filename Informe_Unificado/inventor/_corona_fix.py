from pathlib import Path
P = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02")
d = app.Documents.Open(str(P / "PG-05_Corona_R02.ipt"), False); cd = d.ComponentDefinition
for n in ("Agujeros pasadores Ø8", "Pasantes M8 a carcasa"):
    try: cd.Features.Item(n).Delete(False, False, False)
    except Exception as e: print(n, e)
d.Update(); d.Save2(True)
r = max(fc.Geometry.Radius for fc in cd.SurfaceBodies(1).Faces if fc.SurfaceType == 5891)
print("corona Rext", r*10, [f.Name for f in cd.Features])
a = app.Documents.Open(str(P / "PG-00_Planetario_R02.iam"), False); a.Update(); a.Save2(True)
