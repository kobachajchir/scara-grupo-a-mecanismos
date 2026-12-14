from pathlib import Path
H = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor")
out = H / "Diseno_R03" / "Z-10_Subconjunto_EjeZ_Gripper_R03.iam"
tg = app.TransientGeometry
if out.exists():
    d = app.Documents.Open(str(out), False)
else:
    d = app.Documents.Add(12291, app.FileManager.GetTemplateFile(12291, 8962), False)
    occ = d.ComponentDefinition.Occurrences
    m = tg.CreateMatrix(); o = occ.Add(str(H / "Montaje_R01/Z-00_BNS2525_Referencia.iam"), m); o.Name = "Z-00 THK BNS 2525"; o.Grounded = True
    g = r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Gripper\Gripper_1M\Modelo_3D\Gripper_1_millon_Refuerzo_Experimental.iam"
    m = tg.CreateMatrix(); m.SetTranslation(tg.CreateVector(0, 0, -26.12)); o = occ.Add(g, m); o.Name = "GR-00 Gripper 1L51090"; o.Grounded = True
    d.SaveAs(str(out), False)
b = d.ComponentDefinition.RangeBox
print([round(x*10,1) for x in (b.MinPoint.X,b.MinPoint.Y,b.MinPoint.Z,b.MaxPoint.X,b.MaxPoint.Y,b.MaxPoint.Z)], d.ComponentDefinition.MassProperties.Mass)
