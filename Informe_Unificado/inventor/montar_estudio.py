"""Crea un montaje documental de la revisión, con los ejes nominales de estudio."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "Montaje_R01"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT / ".agents/skills/fusion-technical-sheets/scripts"))
from inventor_sheets import capture_active_view


def stepped_part(name, profile):
    filename = OUT / (name + ".ipt")
    if filename.exists():
        return filename
    document = app.Documents.Add(12290, app.FileManager.GetTemplateFile(12290), False)
    part = document.ComponentDefinition
    sketch = part.Sketches.Add(part.WorkPlanes.Item(2))
    sketch.Name = "Seccion axial"
    points = [sketch.ModelToSketchSpace(tg.CreatePoint(r/10, 0, z/10)) for r, z in profile]
    lines = sketch.SketchLines
    edge = lines.AddByTwoPoints(points[0], points[1])
    first = edge.StartSketchPoint
    for point in points[2:]:
        edge = lines.AddByTwoPoints(edge.EndSketchPoint, point)
    lines.AddByTwoPoints(edge.EndSketchPoint, first)
    revolution = part.Features.RevolveFeatures.AddFull(sketch.Profiles.AddForSolid(), part.WorkAxes.Item(3), 20481)
    revolution.Name = name
    sketch.Visible = False
    document.PropertySets.Item("Design Tracking Properties").Item("Part Number").Value = name
    if not document.Update2(False):
        raise RuntimeError(f"No se actualizó {name}")
    document.SaveAs(str(filename), False)
    return filename


def place(assembly, document, name, position):
    matrix = tg.CreateMatrix()
    matrix.SetTranslation(tg.CreateVector(*(value/10 for value in position)), False)
    occurrence = assembly.ComponentDefinition.Occurrences.Add(str(document), matrix)
    occurrence.Name = name
    occurrence.Grounded = True


def save_assembly(file, components):
    if file.exists():
        return app.Documents.Open(str(file), True)
    assembly = app.Documents.Add(12291, app.FileManager.GetTemplateFile(12291), True)
    for source, name, position in components:
        place(assembly, source, name, position)
    if not assembly.Update2(False):
        raise RuntimeError(f"No se pudo actualizar {file.name}")
    assembly.SaveAs(str(file), False)
    return assembly


def capture(document):
    filename = OUT / "SCARA_R01_isometrico_estudio.png"
    if filename.exists():
        return
    document.Activate()
    cam = app.ActiveView.Camera
    cam.Eye = tg.CreatePoint(125, -165, 125)
    cam.Target = tg.CreatePoint(35, 0, 26)
    cam.UpVector = tg.CreateUnitVector(0, 0, 1)
    cam.Perspective = False
    cam.Fit()
    cam.ApplyWithoutTransition()
    app.ActiveView.Update()
    capture_active_view(app, filename, (1900, 1500))


silence = app.SilentOperation
app.SilentOperation = True
try:
    a1 = stepped_part("A1_Eje_Estudio", (
        (0, 0), (15, 0), (15, 38), (17.5, 38), (17.5, 78), (21, 78),
        (21, 110), (17.5, 110), (17.5, 150), (0, 150),
    ))
    a2 = stepped_part("A2_Perno_Estudio", (
        (0, 0), (12.5, 0), (12.5, 19), (10, 19), (10, 33), (12.5, 33),
        (12.5, 51), (10, 51), (10, 65), (0, 65),
    ))
    shaft = stepped_part("Z-01_BNS2525_Eje_simplificado", (
        (9, 0), (10, 0), (10, 18), (12.5, 18), (12.5, 350), (9, 350),
    ))
    nut1 = stepped_part("Z-02_BNS2525_Tuerca_husillo_envolvente", (
        (12.6, 0), (29, 0), (29, 9.5), (36, 9.5), (36, 44.5), (46, 44.5),
        (46, 52.5), (29, 52.5), (29, 65), (12.6, 65),
    ))
    nut2 = stepped_part("Z-03_BNS2525_Tuerca_estriada_envolvente", (
        (12.6, 0), (26.5, 0), (26.5, 13), (39, 13), (39, 19),
        (31, 19), (31, 68), (26.5, 68), (26.5, 71), (12.6, 71),
    ))
    z_model = OUT / "Z-00_BNS2525_Referencia.iam"
    save_assembly(z_model, [(shaft, "Eje hueco", (0, 0, 0)),
                            (nut1, "Tuerca de husillo", (0, 0, 215)),
                            (nut2, "Tuerca estriada", (0, 0, 60))])
    assembly = save_assembly(OUT / "SCARA_R01_Montaje_documental.iam", [
        (HERE / "Columna_R01/CL-00_Columna_GrupoA.iam", "Columna concéntrica", (0, 0, 0)),
        (a1, "Eje A1 nominal", (0, 0, 268)),
        (HERE / "Brazo_R01/BR-00_Brazo_Extendido_Estudio.iam", "Brazo extendido", (0, 0, 400)),
        (a2, "Eje A2 nominal", (475, 0, 400)),
        (z_model, "BNS 2525 referencia", (750, 0, 385)),
        (ROOT / "Gripper/Gripper_1M/Modelo_3D/Gripper_1_millon_Refuerzo_Experimental.iam",
         "Gripper 1L51090", (750, 0, 123.8)),
    ])
    capture(assembly)
    print(str(OUT))
finally:
    app.SilentOperation = silence
