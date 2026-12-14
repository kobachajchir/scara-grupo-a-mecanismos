"""Genera eslabones de estudio con alojamientos mecanizados y retícula nominal."""
import json
from math import pi
from pathlib import Path


HERE = Path(__file__).resolve().parent
OUT = HERE / "Brazo_R01"
RHO_AL = 2.77e-6  # kg/mm³
ARMS = (
    dict(file="BR-01_Eslabon1", length=475, width=150, height=40, mass=7.885,
         left=46, right=38.5, seats=((0, 37, 62, 18), (475, 22, 47, 14))),
    dict(file="BR-02_Eslabon2", length=275, width=125, height=33, mass=3.1625,
         left=38.5, right=51, seats=((0, 20, 0, 0), (275, 62, 72, 12))),
)


def point(x, y):
    return tg.CreatePoint2d(x / 10, y / 10)


def sketch_at(part, z, title):
    plane = part.WorkPlanes.Item(3)
    if z:
        plane = part.WorkPlanes.AddByPlaneAndOffset(plane, z / 10)
        plane.Visible = False
    sketch = part.Sketches.Add(plane)
    sketch.Name = title
    return sketch


def rectangle(sketch, x1, y1, x2, y2):
    edges = sketch.SketchLines.AddAsTwoPointRectangle(point(x1, y1), point(x2, y2))
    vertex_index = (1, 3)
    for index in vertex_index:
        sketch.GeometricConstraints.AddGround(edges.Item(index).StartSketchPoint)


def circle(sketch, x, diameter, name):
    edge = sketch.SketchCircles.AddByCenterRadius(point(x, 0), diameter / 20)
    sketch.GeometricConstraints.AddGround(edge.CenterSketchPoint)
    dim = sketch.DimensionConstraints.AddDiameter(edge, point(x + diameter, 12))
    dim.Parameter.Name = name


def extrude(part, sketch, length, name, cut=False):
    feature = part.Features.ExtrudeFeatures.AddByDistanceExtent(
        sketch.Profiles.AddForSolid(), f"{length} mm", 20994 if cut else 20993,
        20482 if cut else 20481,
    )
    feature.Name = name
    sketch.Visible = False
    return feature


def make_link(spec):
    length, width, height = (spec[key] for key in ("length", "width", "height"))
    document = app.Documents.Add(12290, app.FileManager.GetTemplateFile(12290), False)
    part = document.ComponentDefinition
    volume_full = (length + spec["left"] + spec["right"]) * width * height
    stock = sketch_at(part, 0, "Contorno de la placa")
    rectangle(stock, -spec["left"], -width / 2, length + spec["right"], width / 2)
    extrude(part, stock, height, "Placa de Al 7075-T6")
    cuts = sketch_at(part, height, "Pasos de los ejes")
    volume_removed = 0
    for index, (x, bore, seat, depth) in enumerate(spec["seats"], 1):
        circle(cuts, x, bore, f"Diametro_paso_{index}")
        volume_removed += pi * bore ** 2 * height / 4
    extrude(part, cuts, height, "Taladros pasantes", cut=True)
    for index, (x, bore, seat, depth) in enumerate(spec["seats"], 1):
        if depth:
            counterbore = sketch_at(part, height, f"Perfil del asiento {index}")
            circle(counterbore, x, seat, f"Diametro_asiento_{index}")
            extrude(part, counterbore, depth, f"Alojamiento escalonado {index}", cut=True)
            volume_removed += pi * (seat ** 2 - bore ** 2) * depth / 4

    x_start = spec["left"] + 15
    x_end = length - spec["right"] - 15
    width_pocket = width - 30
    depth = (volume_full - volume_removed - spec["mass"] / RHO_AL) / ((x_end - x_start) * width_pocket)
    if not 0 < depth < height - 15:
        raise ValueError(f"No hay bolsillo válido para {spec['file']}: profundidad {depth} mm")
    pocket = sketch_at(part, height, "Perfil de alivio entre alojamientos")
    rectangle(pocket, x_start, -width_pocket / 2, x_end, width_pocket / 2)
    extrude(part, pocket, round(depth, 3), "Alivio de masa", cut=True)
    props = document.PropertySets.Item("Design Tracking Properties")
    props.Item("Part Number").Value = spec["file"]
    props.Item("Description").Value = "Eslabón de estudio. Aleación objetivo Al 7075-T6."
    if not document.Update2(False):
        raise RuntimeError(f"No se actualizó {spec['file']}")
    file = OUT / (spec["file"] + ".ipt")
    document.SaveAs(str(file), False)
    volume = part.MassProperties.Volume * 1000
    return dict(spec, ruta=str(file), volumen_mm3=volume, masa_7075_kg=volume * RHO_AL,
                alivio_mm=[x_start, x_end, width_pocket, round(depth, 3)])


def assemble(rows):
    assembly = app.Documents.Add(12291, app.FileManager.GetTemplateFile(12291), False)
    for index, row in enumerate(rows):
        transform = tg.CreateMatrix()
        if index == 1:
            transform.SetTranslation(tg.CreateVector(47.5, 0, 6.5), False)
        occurrence = assembly.ComponentDefinition.Occurrences.Add(row['ruta'], transform)
        occurrence.Grounded = True
    assembly.Update2(False)
    assembly.SaveAs(str(OUT / "BR-00_Brazo_Extendido_Estudio.iam"), False)


old_silence = app.SilentOperation
app.SilentOperation = True
try:
    OUT.mkdir(exist_ok=False)
    rows = [make_link(spec) for spec in ARMS]
    assemble(rows)
    (OUT / "geometria_brazo.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(rows, ensure_ascii=False))
finally:
    app.SilentOperation = old_silence
