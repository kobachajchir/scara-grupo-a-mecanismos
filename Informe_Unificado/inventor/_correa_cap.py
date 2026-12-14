doc = app.ActiveDocument
cd = doc.ComponentDefinition
for wp in cd.WorkPlanes: wp.Visible = False
def walk(occs, lvl=0):
    for o in occs:
        try:
            b = o.RangeBox
            print("  "*lvl, o.Name, [round(x*10,2) for x in (b.MinPoint.X,b.MinPoint.Y,b.MinPoint.Z,b.MaxPoint.X,b.MaxPoint.Y,b.MaxPoint.Z)])
        except Exception as e: print(o.Name, e)
        try: walk(o.SubOccurrences, lvl+1)
        except: pass
walk(cd.Occurrences)
v = app.ActiveView
c = v.Camera
c.ViewOrientationType = 10759
c.Fit(); c.ApplyWithoutTransition()
bg = app.TransientObjects.CreateColor(255,255,255)
p = r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Diseno_R03\Correa\correa_iso.png"
c.SaveAsBitmap(p, 1600, 1000, bg, bg)
doc.Save2(True)
print("ok")
