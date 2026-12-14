from pathlib import Path
P = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02")
OUT = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Diseno_R03")
a = app.Documents.Open(str(P / "PG-00_Planetario_R02.iam"), True)
a.Activate()
bg = app.TransientObjects.CreateColor(255, 255, 255)
v = app.ActiveView
def shot(name):
    c = v.Camera
    c.ViewOrientationType = 10759
    c.Fit(); c.ApplyWithoutTransition()
    c.SaveAsBitmap(str(OUT / name), 1600, 1200, bg, bg)
occs = a.ComponentDefinition.Occurrences
shot("reductor_completo.png")
for o in occs:
    if o.Name.startswith(("Tapa", "Corona")): o.Visible = False
shot("reductor_interior.png")
for o in occs: o.Visible = True
print("ok")
