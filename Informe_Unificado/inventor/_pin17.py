from pathlib import Path
P=Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02")
def doc(n): return app.Documents.Open(str(P/n),False)
pin=doc("PG-07_Perno_Planeta_R02.ipt")
sk=pin.ComponentDefinition.Sketches.Item(1)
for c in sk.SketchCircles: c.Radius=0.85; print("pin r",c.Radius,flush=True)
pin.Update(); pin.Save()
pl=doc("PG-04_Planeta_R02.ipt")
for s in pl.ComponentDefinition.Sketches:
    if "NA6902" in s.Name:
        for c in s.SketchCircles: c.Radius=1.5; print("bore r",c.Radius,flush=True)
pl.Update(); pl.Save()
# nueva envolvente 17x30x23
part=app.Documents.Add(12290, app.FileManager.GetTemplateFile(12290), False)
comp=part.ComponentDefinition
sk=comp.Sketches.Add(comp.WorkPlanes.Item(3))
sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(0,0),1.5)
sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(0,0),0.85)
e=comp.Features.ExtrudeFeatures.AddByDistanceExtent(sk.Profiles.AddForSolid(),"23 mm",20993,20481)
e.Name="Envolvente comercial INA NA6903"
part.PropertySets.Item("Design Tracking Properties").Item("Part Number").Value="INA_NA6903_Envolvente"
part.SaveAs(str(P/"INA_NA6903_Envolvente.ipt"),False)
asm=doc("PG-00_Planetario_R02.iam")
for o in list(asm.ComponentDefinition.Occurrences):
    if o.Name.startswith("NA6902"):
        o.Replace(str(P/"INA_NA6903_Envolvente.ipt"),True); print("rep",o.Name,flush=True)
asm.Update(); asm.Save()
print("ok")
