"""Genera una revisión concéntrica de la columna mediante el MCP de Inventor."""
import json
from math import cos, pi, sin
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "Columna_R01"
G = json.loads((HERE / "geometria_columna.json").read_text(encoding="utf-8"))


def update_and_save(document, name):
    if not document.Update2(False):
        raise RuntimeError(f"Inventor no pudo recalcular {name}")
    target = OUT / name
    document.SaveAs(str(target), False)
    return target


def copy_part(source, part_number, changes):
    original = app.Documents.Open(str(ROOT / (source + ".ipt")), False)
    target = OUT / (part_number + ".ipt")
    original.SaveAs(str(target), True)
    document = app.Documents.Open(str(target), False)
    for name, value in changes.items():
        document.ComponentDefinition.Parameters.Item(name).Expression = f"{value} mm"
    properties = document.PropertySets.Item("Design Tracking Properties")
    properties.Item("Part Number").Value = part_number
    return document


def drill_pattern(document, radius):
    definition = document.ComponentDefinition
    for index in range(1, definition.Features.HoleFeatures.Count + 1):
        definition.Features.HoleFeatures.Item(index).Suppressed = True
    if not document.Update2(False):
        raise RuntimeError(f"No se pudo actualizar el blank de {document.DisplayName}")
    top = definition.RangeBox.MaxPoint.Z
    plane = definition.WorkPlanes.AddByPlaneAndOffset(definition.WorkPlanes.Item(3), top)
    plane.Visible = False
    sketch = definition.Sketches.Add(plane)
    sketch.Name = "Contorno de los seis pasos"
    count = G["cantidad_pernos"]
    for index in range(count):
        angle = 2 * pi * index / count
        point = tg.CreatePoint2d(radius * cos(angle) / 10, radius * sin(angle) / 10)
        curve = sketch.SketchCircles.AddByCenterRadius(point, G["diametro_paso_perno_mm"] / 20)
        sketch.GeometricConstraints.AddGround(curve.CenterSketchPoint)
        dimension = sketch.DimensionConstraints.AddDiameter(curve, tg.CreatePoint2d(point.X + 1, point.Y + 1))
        dimension.Parameter.Expression = f'{G["diametro_paso_perno_mm"]} mm'
    extrude = definition.Features.ExtrudeFeatures
    feature = extrude.AddByDistanceExtent(sketch.Profiles.AddForSolid(), top + .1, 20994, 20482)
    feature.Name = "Seis pasos pasantes Ø11"
    sketch.Visible = False
    if not document.Update2(False):
        raise RuntimeError(f"No se pudieron cortar los seis pasos de {document.DisplayName}")
    count_cylinders = 0
    for body_index in range(1, definition.SurfaceBodies.Count + 1):
        faces = definition.SurfaceBodies.Item(body_index).Faces
        for face_index in range(1, faces.Count + 1):
            face = faces.Item(face_index)
            if face.SurfaceType == 5891 and abs(face.Geometry.Radius * 20 - G['diametro_paso_perno_mm']) < .001:
                count_cylinders += 1
    if count_cylinders != count:
        raise ValueError(f"{document.DisplayName}: se esperaban {count} pasos y hay {count_cylinders}")


def source_part(source, code, changes, bolt_radius=None):
    document = copy_part(source, code, changes)
    if bolt_radius is not None:
        drill_pattern(document, bolt_radius)
    if not document.Update2(False):
        raise RuntimeError(f"Inventor no pudo recalcular {code}")
    document.Save2(False)
    return OUT / (code + ".ipt")


def make_weld():
    document = app.Documents.Add(12290, app.FileManager.GetTemplateFile(12290), False)
    definition = document.ComponentDefinition
    sketch = definition.Sketches.Add(definition.WorkPlanes.Item(2))
    sketch.Name = "Cateto del filete"
    radius = G["diametro_exterior_tubo_mm"] / 20
    leg = G["cateto_cordon_mm"] / 10
    vertices = [
        sketch.ModelToSketchSpace(tg.CreatePoint(x, 0, z))
        for x, z in ((radius, 0), (radius + leg, 0), (radius, leg))
    ]
    lines = sketch.SketchLines
    first = lines.AddByTwoPoints(vertices[0], vertices[1])
    second = lines.AddByTwoPoints(first.EndSketchPoint, vertices[2])
    third = lines.AddByTwoPoints(second.EndSketchPoint, first.StartSketchPoint)
    for line in (first, second, third):
        for point in (line.StartSketchPoint,):
            sketch.GeometricConstraints.AddGround(point)
    profile = sketch.Profiles.AddForSolid()
    feature = definition.Features.RevolveFeatures.AddFull(profile, definition.WorkAxes.Item(3), 20481)
    feature.Name = "Filete circular"
    sketch.Visible = False
    return update_and_save(document, "CL-05_Cordon.ipt")


def place(assembly, name, source, z_mm, flipped=False):
    transform = tg.CreateMatrix()
    if flipped:
        transform.SetToRotation(pi, tg.CreateVector(1, 0, 0), tg.CreatePoint(0, 0, 0))
    transform.SetTranslation(tg.CreateVector(0, 0, z_mm / 10), False)
    occurrence = assembly.ComponentDefinition.Occurrences.Add(str(source), transform)
    occurrence.Name = name
    occurrence.Grounded = True


def generate():
    tube = source_part("Tubo", "CL-01_Tubo", {
        "d20": G["diametro_exterior_tubo_mm"], "d21": G["largo_tubo_mm"],
        "d23": G["diametro_interior_tubo_mm"],
    })
    flange_bottom = source_part("Brida_Inf", "CL-02_Brida_D1", {
        "d0": G["diametro_brida_D1_mm"], "d1": G["espesor_D1_mm"],
        "d3": G["diametro_interior_tubo_mm"],
    }, G["radio_pernos_D1_mm"])
    flange_top = source_part("Brida_Sup", "CL-03_Brida_D2", {
        "d0": G["diametro_brida_D2_mm"], "d1": G["espesor_D2_mm"],
        "d3": G["diametro_interior_tubo_mm"],
    }, G["radio_pernos_D2_mm"])
    foundation = source_part("Base_Fundacion", "CL-04_Fundacion", {
        "d3": G["espesor_fundacion_mm"], "d5": G["diametro_paso_fundacion_mm"],
    }, G["radio_pernos_D1_mm"])
    weld = make_weld()
    assembly = app.Documents.Add(12291, app.FileManager.GetTemplateFile(12291), False)
    z_d1 = G["espesor_fundacion_mm"]
    z_lower = z_d1 + G["espesor_D1_mm"]
    z_upper = z_lower + G["largo_tubo_mm"]
    place(assembly, "Placa de fundacion", foundation, 0)
    place(assembly, "Brida D1", flange_bottom, z_d1)
    place(assembly, "Tubo de columna", tube, z_lower)
    place(assembly, "Brida D2", flange_top, z_upper)
    place(assembly, "Cordon inferior", weld, z_lower)
    place(assembly, "Cordon superior", weld, z_upper, flipped=True)
    return update_and_save(assembly, "CL-00_Columna_GrupoA.iam")


old_silence = app.SilentOperation
app.SilentOperation = True
try:
    if not OUT.exists():
        OUT.mkdir()
        print(str(generate()))
    else:
        for name, radius in (
            ("CL-02_Brida_D1", G["radio_pernos_D1_mm"]),
            ("CL-03_Brida_D2", G["radio_pernos_D2_mm"]),
            ("CL-04_Fundacion", G["radio_pernos_D1_mm"]),
        ):
            document = app.Documents.Open(str(OUT / (name + ".ipt")), False)
            extrudes = document.ComponentDefinition.Features.ExtrudeFeatures
            if not any(extrudes.Item(index).Name == "Seis pasos pasantes Ø11" for index in range(1, extrudes.Count + 1)):
                drill_pattern(document, radius)
                document.Save2(False)
            print(f"{name}: seis pasos Ø11", flush=True)
        assembly = app.Documents.Open(str(OUT / "CL-00_Columna_GrupoA.iam"), False)
        if not assembly.Update2(False):
            raise RuntimeError("No se actualizó el conjunto de columna con los pasos definitivos.")
        assembly.Save2(False)
finally:
    app.SilentOperation = old_silence
