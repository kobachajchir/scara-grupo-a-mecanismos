"""Integra el dentado de Design Accelerator en un montaje R02 independiente.

Ejecutar con app y tg expuestos por el MCP de Inventor. Las piezas fuente
del generador conservan sus parámetros. Los cuerpos agregados son de estudio.
"""
import json
from math import atan2, cos, pi, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "Planetario_R02"
COL = json.loads((HERE / "geometria_columna.json").read_text(encoding="utf-8"))
NUM = json.loads((HERE.parent / "calculo/resultados.json").read_text())["base"]


def save_part(part, name):
    part.PropertySets.Item("Design Tracking Properties").Item("Part Number").Value = name
    part.SaveAs(str(OUT / (name + ".ipt")), False)
    return part


def copy_part(source, name):
    filename = OUT / (name + ".ipt")
    source.SaveAs(str(filename), True)
    return app.Documents.Open(str(filename), False)


def disk(part, title, outer, thickness, hole=0., z=0., negative=False):
    comp = part.ComponentDefinition
    plane = comp.WorkPlanes.Item(3)
    if z:
        plane = comp.WorkPlanes.AddByPlaneAndOffset(plane, z / 10)
        plane.Visible = False
    sketch = comp.Sketches.Add(plane)
    circles = sketch.SketchCircles
    circles.AddByCenterRadius(tg.CreatePoint2d(0, 0), outer / 20)
    if hole:
        circles.AddByCenterRadius(tg.CreatePoint2d(0, 0), hole / 20)
    ext = comp.Features.ExtrudeFeatures.AddByDistanceExtent(
        sketch.Profiles.AddForSolid(), f"{thickness} mm", 20994 if negative else 20993, 20481
    )
    ext.Name = title
    sketch.Visible = False


def doc_part():
    return app.Documents.Add(12290, app.FileManager.GetTemplateFile(12290), False)


def placement(x=0., y=0., z=0., theta=0., axis=None):
    mat = tg.CreateMatrix()
    if theta:
        mat.SetToRotation(theta, axis or tg.CreateVector(0, 0, 1), tg.CreatePoint(0, 0, 0))
    mat.SetTranslation(tg.CreateVector(x / 10, y / 10, z / 10), False)
    return mat


def place(assembly, document, title, matrix):
    occurrence = assembly.ComponentDefinition.Occurrences.Add(str(document.FullFileName), matrix)
    occurrence.Name = title
    occurrence.Grounded = True
    return occurrence


def generated(pair):
    document = app.Documents.Open(str(OUT / (pair + ".iam")), False)
    return list(document.ComponentDefinition.Occurrences.Item(1).Definition.Occurrences)


sub_path = OUT / "PG-00_Planetario_R02.iam"
robot_path = HERE / "Montaje_R01/SCARA_R02_Montaje_Con_Planetario.iam"
if sub_path.exists() or robot_path.exists():
    raise FileExistsError("El montaje R02 ya existe")

solar_src, planeta_src = generated("PG-01_Solar_Planeta")
planeta_int, corona_src = generated("PG-02_Planeta_Corona")
get_doc = lambda occ: occ.Definition.Document
planet_mat = planeta_src.Transformation
planet_phase = atan2(planet_mat.Cell(2, 1), planet_mat.Cell(1, 1))
ring_mat = corona_src.Transformation
ring_phase = atan2(ring_mat.Cell(2, 1), ring_mat.Cell(1, 1)) + planet_phase * 26 / 65
center = get_doc(planeta_src).ComponentDefinition.Parameters.Item("da_aw").Value * 10
width = get_doc(planeta_src).ComponentDefinition.Parameters.Item("da_b").Value * 10
ring_box = corona_src.Definition.RangeBox
ring_d = 10 * (ring_box.MaxPoint.X - ring_box.MinPoint.X)
carrier_src = app.Documents.Open(str(ROOT / "Porta_Planetarios.ipt"), False)
carrier_width = carrier_src.ComponentDefinition.Parameters.Item("d1").Value * 10
gap = NUM["planet_ax_gap"]

solar = copy_part(get_doc(solar_src), "PG-03_Solar_Eje_R02")
disk(solar, "Asiento preliminar 6206", 30, 16, negative=True)
disk(solar, "Espiga de entrada para acople", 20, 22, z=-16, negative=True)
solar.Save()

planet = copy_part(get_doc(planeta_src), "PG-04_Planeta_R02")
comp = planet.ComponentDefinition
hole = comp.Sketches.Add(comp.WorkPlanes.Item(3))
hole.Name = "Alojamiento nominal INA NA6902"
hole.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(0, 0), 1.4)
comp.Features.ExtrudeFeatures.AddByThroughAllExtent(hole.Profiles.AddForSolid(), 20993, 20482).Name = "Paso 28 para NA6902"
hole.Visible = False
planet.Save()

ring = copy_part(get_doc(corona_src), "PG-05_Corona_R02")
ring.Save()
carrier = copy_part(carrier_src, "PG-06_Porta_Planetas_R02")
carrier.Save()

pin = doc_part()
disk(pin, "Pasador liso de estudio", 15, width + gap + carrier_width)
save_part(pin, "PG-07_Perno_Planeta_R02")

bearings = {}
for name, d, D, b in (("INA_NA6902_XL", 15, 28, 23), ("FAG_32007X", 35, 62, 18),
                      ("FAG_6206", 30, 62, 16), ("FAG_7204B", 20, 47, 14),
                      ("SKF_7307_BECBP", 35, 80, 21)):
    part = doc_part()
    disk(part, f"Envolvente comercial {name}", D, b, d)
    bearings[name] = save_part(part, name + "_Envolvente")

housing = doc_part()
disk(housing, "Brida superior de 17 mm", COL["diametro_brida_D2_mm"], NUM["e_caja"], ring_d)
disk(housing, "Cuerpo centrador de estudio", COL["diametro_interior_tubo_mm"] - 2, 100, ring_d, negative=True)
comp = housing.ComponentDefinition
holes = comp.Sketches.Add(comp.WorkPlanes.Item(3))
for i in range(COL["cantidad_pernos"]):
    a = 2 * pi * i / COL["cantidad_pernos"]
    r = COL["radio_pernos_D2_mm"] / 10
    holes.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(r * cos(a), r * sin(a)), COL["diametro_paso_perno_mm"] / 20)
comp.Features.ExtrudeFeatures.AddByThroughAllExtent(holes.Profiles.AddForSolid(), 20993, 20482).Name = "Patrón de fijación D2"
holes.Visible = False
save_part(housing, "PG-08_Caja_Centradora_R02")

assembly = app.Documents.Add(12291, app.FileManager.GetTemplateFile(12291), True)
place(assembly, solar, "Solar integral 13 dientes", placement())
place(assembly, ring, "Corona interna 65 dientes", placement(theta=ring_phase))
place(assembly, bearings["FAG_6206"], "6206 solar - envolvente", placement(z=-16))
# La parte histórica del porta usa X axial. Permutación X→Z, Y→X, Z→Y.
carrier_pose = tg.CreateMatrix()
carrier_pose.SetCoordinateSystem(tg.CreatePoint(0, 0, -(carrier_width + gap) / 10),
                                 tg.CreateVector(0, 0, 1), tg.CreateVector(1, 0, 0), tg.CreateVector(0, 1, 0))
place(assembly, carrier, "Porta planetas R02", carrier_pose)
for i in range(3):
    a = 2 * pi * i / 3
    x, y = -center * sin(a), center * cos(a)
    place(assembly, planet, f"Planeta {i+1} - 26 dientes", placement(x, y, theta=planet_phase + 1.5*a))
    place(assembly, bearings["INA_NA6902_XL"], f"NA6902-XL {i+1} - envolvente", placement(x, y, (width-23)/2))
    place(assembly, pin, f"Perno de planeta {i+1}", placement(x, y, -(carrier_width + gap)))
assembly.SaveAs(str(sub_path), False)

old = app.Documents.Open(str(HERE / "Montaje_R01/A2-00_Estudio_PolyChain_640.iam"), False)
old.SaveAs(str(robot_path), True)
robot = app.Documents.Open(str(robot_path), True)
top = robot.ComponentDefinition.Occurrences.ItemByName("Eje A1 nominal").Transformation.Translation.Z * 10
place(robot, assembly, "Planetario R02 13-26-65", placement(z=top-carrier_width-gap, theta=pi, axis=tg.CreateVector(1, 0, 0)))
place(robot, housing, "Caja centradora R02 en D2", placement(z=NUM["z_carga"]))
robot.Save()
print(sub_path, robot_path)
