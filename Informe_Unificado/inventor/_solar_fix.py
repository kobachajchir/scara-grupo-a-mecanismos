P = r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02\PG-03_Solar_Eje_R02.ipt"
d = app.Documents.Open(P, False)
cd = d.ComponentDefinition
print([f.Name for f in cd.Features])
tg = app.TransientGeometry
if "Chavetero 6x22" not in [f.Name for f in cd.Features]:
    wp = [w for w in cd.WorkPlanes if not w.IsCoordinateSystemElement][-1]
    print("wp", wp.Name)
    sk = cd.Sketches.Add(wp)
    def Q(y, z): return sk.ModelToSketchSpace(tg.CreatePoint(.75, y/10, z/10))
    a, b = -56.1, -40.1
    l1 = sk.SketchLines.AddByTwoPoints(Q(-3, a), Q(-3, b))
    l2 = sk.SketchLines.AddByTwoPoints(Q(3, a), Q(3, b))
    c1 = sk.SketchArcs.AddByThreePoints(l1.EndSketchPoint, Q(0, b+3), l2.EndSketchPoint)
    c2 = sk.SketchArcs.AddByThreePoints(l1.StartSketchPoint, Q(0, a-3), l2.StartSketchPoint)
    prof = sk.Profiles.AddForSolid()
    ed = cd.Features.ExtrudeFeatures.CreateExtrudeDefinition(prof, 20482)
    ed.SetDistanceExtent("10 mm", 20993)
    ef = cd.Features.ExtrudeFeatures.Add(ed); ef.Name = "Chavetero 6x22"
    for fc in ef.Faces:
        bb = fc.Evaluator.RangeBox
        if fc.SurfaceType == 5891: print("arc", round(bb.MinPoint.Z*10,2), round(bb.MaxPoint.Z*10,2))
print(cd.MassProperties.Mass)
d.Save2(True); d.Close(True)
