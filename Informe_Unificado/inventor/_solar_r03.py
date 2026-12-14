"""R03: solar con asiento 6206 reubicado (z -31,1 a -15,1), ranuras DIN 471 y chavetero de la espiga."""
P = r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02\PG-03_Solar_Eje_R02.ipt"
d = app.Documents.Open(P, False)
cd = d.ComponentDefinition
pm = cd.Parameters.ModelParameters
pm.Item("d20").Expression = "35,1 mm"     # Ø30 de 0 a -35,1
pm.Item("d22").Expression = "-35,1 mm"    # plano de la espiga
pm.Item("d23").Expression = "26 mm"       # espiga Ø20 de -35,1 a -61,1
d.Update()
names = [f.Name for f in cd.Features]
tg = app.TransientGeometry
if "Ranuras DIN 471" not in names:
    xz = cd.WorkPlanes.Item(2)
    sk = cd.Sketches.Add(xz)
    sk.Name = "Ranuras"
    def P2(x, z):
        return sk.ModelToSketchSpace(tg.CreatePoint(x/10, 0, z/10))
    for z0, z1 in ((-15.1, -13.5), (-32.7, -31.1)):
        sk.SketchLines.AddAsTwoPointRectangle(P2(14.3, z0), P2(16, z1))
    zax = sk.AddByProjectingEntity(cd.WorkAxes.Item(3))
    oc = app.TransientObjects.CreateObjectCollection()
    prof = sk.Profiles.AddForSolid()
    rf = cd.Features.RevolveFeatures.AddFull(prof, zax, 20482)  # corte
    rf.Name = "Ranuras DIN 471"
if "Chavetero 6x22" not in names:
    wp = cd.WorkPlanes.AddByPlaneAndOffset(cd.WorkPlanes.Item(1), "7,5 mm")
    wp.Visible = False
    sk = cd.Sketches.Add(wp)
    def Q(y, z):
        return sk.ModelToSketchSpace(tg.CreatePoint(.75, y/10, z/10))
    a, b = -59.1, -37.1
    l1 = sk.SketchLines.AddByTwoPoints(Q(-3, a+3), Q(-3, b-3))
    l2 = sk.SketchLines.AddByTwoPoints(Q(3, a+3), Q(3, b-3))
    sk.SketchArcs.AddByCenterStartEndPoint(Q(0, b-3), l1.EndSketchPoint, l2.EndSketchPoint)
    sk.SketchArcs.AddByCenterStartEndPoint(Q(0, a+3), l2.StartSketchPoint, l1.StartSketchPoint)
    prof = sk.Profiles.AddForSolid()
    ed = cd.Features.ExtrudeFeatures.CreateExtrudeDefinition(prof, 20482)
    ed.SetDistanceExtent("10 mm", 20993)  # kPositiveExtentDirection
    ef = cd.Features.ExtrudeFeatures.Add(ed)
    ef.Name = "Chavetero 6x22"
d.Update()
body = cd.SurfaceBodies(1)
b = body.RangeBox
print("range z", round(b.MinPoint.Z*10,2), round(b.MaxPoint.Z*10,2), "vol", round(body.Volume(0.01)*1000,0), "mm3")
for f in cd.Features: print(f.Name, f.HealthStatus)
d.Save2(True)
d.Close(True)
