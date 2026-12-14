"""R03: eslabones en mm con extremos redondeados, bujes de motor con pared >= 15 mm y envolvente de motor.

Las dimensiones del motor son una HIPOTESIS (clase de brida 180, tipica de servo de 1,5-3 kW):
centraje 114,3 mm, circulo de 200 mm con 4 x Ø13,5. Reemplazar por la hoja de datos del motor elegido.
"""
import json
from math import cos, pi, sin
from pathlib import Path

HERE = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor")
OUT = HERE / "Diseno_R03"
OUT.mkdir(exist_ok=True)
RHO_AL = 2.77e-6  # kg/mm3 (7075-T6 2,77 g/cm3)
WALL_MIN = 15.0
MM = 11269  # kMillimeterLengthUnits


def P(x, y):
    return tg.CreatePoint2d(x / 10, y / 10)


def new_part(number, description, material_density=None):
    doc = app.Documents.Add(12290, app.FileManager.GetTemplateFile(12290), False)
    doc.UnitsOfMeasure.LengthUnits = MM
    props = doc.PropertySets.Item("Design Tracking Properties")
    props.Item("Part Number").Value = number
    props.Item("Description").Value = description
    return doc


def set_material(doc, names):
    for lib in (app.AssetLibraries.Item(i) for i in range(1, app.AssetLibraries.Count + 1)):
        for k in range(1, lib.MaterialAssets.Count + 1):
            a = lib.MaterialAssets.Item(k)
            if any(n.casefold() in (a.DisplayName or "").casefold() for n in names):
                doc.ActiveMaterial = a.CopyTo(doc)
                return a.DisplayName
    return None


def sketch(part, z=0.0, name=""):
    plane = part.WorkPlanes.Item(3)
    if z:
        plane = part.WorkPlanes.AddByPlaneAndOffset(plane, z / 10)
        plane.Visible = False
    s = part.Sketches.Add(plane)
    if name:
        s.Name = name
    return s


def extrude(part, s, dist, name, cut=False):
    f = part.Features.ExtrudeFeatures.AddByDistanceExtent(
        s.Profiles.AddForSolid(), f"{dist} mm", 20994 if cut else 20993, 20482 if cut else 20481)
    f.Name = name
    s.Visible = False
    return f


def rounded_rect(s, x1, y1, x2, y2, r):
    """Rectangulo con esquinas redondeadas con radio r."""
    L = s.SketchLines
    a = [L.AddByTwoPoints(P(x1 + r, y1), P(x2 - r, y1)), L.AddByTwoPoints(P(x2, y1 + r), P(x2, y2 - r)),
         L.AddByTwoPoints(P(x2 - r, y2), P(x1 + r, y2)), L.AddByTwoPoints(P(x1, y2 - r), P(x1, y1 + r))]
    A = s.SketchArcs
    A.AddByCenterStartEndPoint(P(x2 - r, y1 + r), a[0].EndSketchPoint, a[1].StartSketchPoint)
    A.AddByCenterStartEndPoint(P(x2 - r, y2 - r), a[1].EndSketchPoint, a[2].StartSketchPoint)
    A.AddByCenterStartEndPoint(P(x1 + r, y2 - r), a[2].EndSketchPoint, a[3].StartSketchPoint)
    A.AddByCenterStartEndPoint(P(x1 + r, y1 + r), a[3].EndSketchPoint, a[0].StartSketchPoint)
def save(doc, name):
    if not doc.Update2(False):
        raise RuntimeError("Update fallo " + name)
    path = OUT / name
    doc.SaveAs(str(path), False)
    return path


def link(spec):
    L, W, H = spec["length"], spec["width"], spec["height"]
    doc = new_part(spec["file"] + "_R03", spec["desc"])
    mat = set_material(doc, ["7075", "aluminum 6061", "aluminio 6061"])
    part = doc.ComponentDefinition
    s = sketch(part, 0, "Contorno")
    rounded_rect(s, -spec["left"], -W / 2, L + spec["right"], W / 2, spec["corner"])
    extrude(part, s, H, "Placa")
    cuts = sketch(part, H, "Pasos de los ejes")
    for i, (x, bore, seat, depth) in enumerate(spec["seats"], 1):
        cuts.SketchCircles.AddByCenterRadius(P(x, 0), bore / 20)
    extrude(part, cuts, H, "Taladros pasantes", cut=True)
    for i, (x, bore, seat, depth) in enumerate(spec["seats"], 1):
        if depth:
            c = sketch(part, H, f"Asiento {i}")
            c.SketchCircles.AddByCenterRadius(P(x, 0), seat / 20)
            extrude(part, c, depth, f"Alojamiento escalonado {i}", cut=True)
    V0 = part.MassProperties.Volume * 1000
    x0, x1 = spec["left"] + WALL_MIN, L - spec["right"] - WALL_MIN
    pw = W - 2 * WALL_MIN
    depth = (V0 - spec["mass"] / RHO_AL) / ((x1 - x0) * pw)
    pocket = sketch(part, H, "Perfil de alivio")
    rounded_rect(pocket, x0, -pw / 2, x1, pw / 2, 10)
    # volumen exacto: area con esquinas R10 = a*b - (4-pi)*r^2
    area = (x1 - x0) * pw - (4 - pi) * 100
    depth = (V0 - spec["mass"] / RHO_AL) / area
    print("depth", depth, V0, spec["mass"]/RHO_AL, area, flush=True)
    extrude(part, pocket, round(depth, 3), "Alivio de masa", cut=True)
    f = save(doc, spec["file"] + "_R03.ipt")
    vol = part.MassProperties.Volume * 1000
    return dict(spec, ruta=str(f), material=mat, volumen_mm3=vol, masa_kg=vol * RHO_AL, alivio=[x0, x1, pw, round(depth, 3)])


def bushing():
    """Buje (alojamiento) de motor con brida: pared minima 15 mm alrededor del centraje."""
    pilot, wall_target = 114.3, 18.0
    D_out = 150.0            # pared radial = (150-114,3)/2 = 17,85 mm
    flange_D, flange_t, h_total = 280.0, 22.0, 60.0
    pcd_motor, d_motor = 200.0, 13.5
    pcd_mount, d_mount = 230.0, 11.0
    doc = new_part("BM-01", "Buje de alojamiento de motor, aluminio 6061-T6, pared >= 15 mm")
    set_material(doc, ["6061"])
    part = doc.ComponentDefinition
    s = sketch(part, 0, "Perfil de brida")
    s.SketchCircles.AddByCenterRadius(P(0, 0), flange_D / 20)
    extrude(part, s, flange_t, "Brida")
    s = sketch(part, flange_t, "Perfil de cuello")
    s.SketchCircles.AddByCenterRadius(P(0, 0), D_out / 20)
    extrude(part, s, h_total - flange_t, "Cuello")
    s = sketch(part, h_total, "Centraje del motor")
    s.SketchCircles.AddByCenterRadius(P(0, 0), pilot / 20)
    extrude(part, s, h_total, "Alojamiento del centraje", cut=True)
    s = sketch(part, flange_t, "Taladros del motor y de fijacion")
    for i in range(4):
        a = pi / 4 + i * pi / 2
        s.SketchCircles.AddByCenterRadius(P(pcd_motor / 2 * cos(a), pcd_motor / 2 * sin(a)), d_motor / 20)
    for i in range(6):
        a = i * pi / 3
        s.SketchCircles.AddByCenterRadius(P(pcd_mount / 2 * cos(a), pcd_mount / 2 * sin(a)), d_mount / 20)
    extrude(part, s, flange_t, "Taladros", cut=True)
    f = save(doc, "BM-01_Buje_Motor_R03.ipt")
    vol = part.MassProperties.Volume * 1000
    wall_r = (D_out - pilot) / 2
    rim_motor = flange_D / 2 - (pcd_motor / 2 + d_motor / 2)
    rim_mount = flange_D / 2 - (pcd_mount / 2 + d_mount / 2)
    return dict(ruta=str(f), pilot=pilot, D_out=D_out, pared_radial=wall_r, flange_D=flange_D, flange_t=flange_t,
                h_total=h_total, pcd_motor=pcd_motor, d_motor=d_motor, pcd_mount=pcd_mount, d_mount=d_mount,
                borde_motor=rim_motor, borde_fijacion=rim_mount, volumen_mm3=vol, masa_Al6061_kg=vol * 2.70e-6)


def motor_envelope():
    doc = new_part("MOT-REF", "Envolvente de motor clase 180 (hipotesis de referencia)")
    part = doc.ComponentDefinition
    s = sketch(part, 0, "Perfil brida cuadrada")
    s.SketchLines.AddAsTwoPointRectangle(P(-90, -90), P(90, 90))
    extrude(part, s, 22, "Brida 180x180")
    s = sketch(part, 0, "Perfil centraje")
    s.SketchCircles.AddByCenterRadius(P(0, 0), 114.3 / 20)
    f = part.Features.ExtrudeFeatures.AddByDistanceExtent(
        s.Profiles.AddForSolid(), "12 mm", 20482, 20481)
    f.Name = "Centraje 114,3 x 12"
    s = sketch(part, 22, "Perfil cuerpo")
    s.SketchCircles.AddByCenterRadius(P(0, 0), 85 / 10)
    extrude(part, s, 160, "Cuerpo del motor")
    path = save(doc, "MOT-REF_Motor_clase180_R03.ipt")
    return str(path)


arms = [
    dict(file="BR-01_Eslabon1", desc="Eslabon 1, Al 7075-T6", length=475, width=150, height=40, mass=7.885,
         left=46, right=38.5, corner=25, seats=((0, 37, 62, 18), (475, 22, 47, 14))),
    dict(file="BR-02_Eslabon2", desc="Eslabon 2, Al 7075-T6", length=275, width=125, height=33, mass=3.1625,
         left=38.5, right=51, corner=25, seats=((0, 20, 0, 0), (275, 62, 72, 12))),
]
old = app.SilentOperation
app.SilentOperation = True
try:
    rows = [link(a) for a in arms]
    bm = bushing()
    mot = motor_envelope()
finally:
    app.SilentOperation = old
res = dict(eslabones=rows, buje=bm, motor=mot)
(OUT / "geometria_r03.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False))





