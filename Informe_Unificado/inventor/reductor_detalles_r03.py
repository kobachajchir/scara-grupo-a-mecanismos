"""R03: detalles del reductor planetario (correr con run_inv.py).

- Corona PG-05 (Ø147, pared de 6 mm bajo el fondo): sin agujeros; queda apretada entre la carcasa y la tapa.
- Tapa PG-10 (nueva): apoya en la corona y lleva 6 x Ø9 en c. Ø170 (M8 a la carcasa, por fuera de la corona).
- Puentes PG-11 (nuevos): 3 columnas Ø16 entre PG-06 y PG-09, a r = 45 entre planetas, con M8.
- Placas PG-06 y PG-09: agujeros Ø9 para los tornillos de los puentes.
- Pernos PG-07: espigas de 3 mm y ranuras DIN 471 (anillo 17) a ras de cada placa.
"""
from math import cos, sin, radians
from pathlib import Path

P = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02")
tg = app.TransientGeometry
CUT, JOIN, NEW = 20482, 20481, 20485
POS, NEG, SYM = 20993, 20994, 20995
BR_ANG, BR_R = (30, 150, 270), 45.0


def opn(name):
    return app.Documents.Open(str(P / name), False)


def has(cd, name):
    return any(f.Name == name for f in cd.Features)


def circles(sk, pts, d, to_sketch):
    for p in pts:
        sk.SketchCircles.AddByCenterRadius(to_sketch(*p), d / 20)


def cut_through(cd, sk, name):
    prof = sk.Profiles.AddForSolid()
    ed = cd.Features.ExtrudeFeatures.CreateExtrudeDefinition(prof, CUT)
    ed.SetThroughAllExtent(SYM)
    f = cd.Features.ExtrudeFeatures.Add(ed)
    f.Name = name
    return f


def material(d, name):
    try:
        asset = next((a for a in d.MaterialAssets if a.DisplayName == name), None)
        if asset is None:
            asset = app.ActiveMaterialLibrary.MaterialAssets.Item(name).CopyTo(d)
        d.ActiveMaterial = asset
    except Exception as e:
        print("material", name, e)


# 2. Placas PG-06 y PG-09 (eje X de pieza; X asm = y pieza, Y asm = z pieza).
for name in ("PG-06_Porta_Planetas_R02.ipt", "PG-09_Porta_Superior_R03.ipt"):
    d = opn(name); cd = d.ComponentDefinition
    if not has(cd, "Agujeros puentes"):
        sk = cd.Sketches.Add(cd.WorkPlanes.Item(1))
        to = lambda x, y: sk.ModelToSketchSpace(tg.CreatePoint(0, x / 10, y / 10))
        circles(sk, [(BR_R * cos(radians(a)), BR_R * sin(radians(a))) for a in BR_ANG], 9, to)
        cut_through(cd, sk, "Agujeros puentes")
    d.Update(); d.Save2(True)

# 3. Perno PG-07: espigas de 3 mm y ranuras DIN 471 (d2 = 16,2; m = 1,1).
d = opn("PG-07_Perno_Planeta_R02.ipt"); cd = d.ComponentDefinition
if not has(cd, "Espiga inferior"):
    for nm, z0, direc in (("Espiga inferior", 0.0, NEG), ("Espiga superior", 116.2, POS)):
        wp = cd.WorkPlanes.AddByPlaneAndOffset(cd.WorkPlanes.Item(3), f"{z0} mm"); wp.Visible = False
        sk = cd.Sketches.Add(wp)
        sk.SketchCircles.AddByCenterRadius(sk.ModelToSketchSpace(tg.CreatePoint(0, 0, z0 / 10)), .85)
        ed = cd.Features.ExtrudeFeatures.CreateExtrudeDefinition(sk.Profiles.AddForSolid(), JOIN)
        ed.SetDistanceExtent("3 mm", direc)
        cd.Features.ExtrudeFeatures.Add(ed).Name = nm
    sk = cd.Sketches.Add(cd.WorkPlanes.Item(2))
    to = lambda x, z: sk.ModelToSketchSpace(tg.CreatePoint(x / 10, 0, z / 10))
    for z0, z1 in ((-1.1, 0.0), (116.2, 117.3)):
        sk.SketchLines.AddAsTwoPointRectangle(to(8.1, z0), to(9.5, z1))
    ax = sk.AddByProjectingEntity(cd.WorkAxes.Item(3))
    cd.Features.RevolveFeatures.AddFull(sk.Profiles.AddForSolid(), ax, CUT).Name = "Ranuras DIN 471-17"
d.Update(); d.Save2(True)


def new_part(fname):
    path = P / fname
    if path.exists():
        return app.Documents.Open(str(path), False), False
    nd = app.Documents.Add(12290, app.FileManager.GetTemplateFile(12290, 8962), False)
    nd.SaveAs(str(path), False)
    return nd, True


def ring(cd, plane, z0, ro, ri, h, name, op=NEW):
    wp = plane if z0 == 0 else cd.WorkPlanes.AddByPlaneAndOffset(cd.WorkPlanes.Item(3), f"{z0} mm")
    if z0:
        wp.Visible = False
    sk = cd.Sketches.Add(wp)
    c = sk.ModelToSketchSpace(tg.CreatePoint(0, 0, z0 / 10))
    sk.SketchCircles.AddByCenterRadius(c, ro / 10)
    if ri:
        sk.SketchCircles.AddByCenterRadius(c, ri / 10)
    ed = cd.Features.ExtrudeFeatures.CreateExtrudeDefinition(sk.Profiles.AddForSolid(), op)
    ed.SetDistanceExtent(f"{h} mm", POS)
    cd.Features.ExtrudeFeatures.Add(ed).Name = name


# 4. Tapa PG-10: pared Ø189,6/Ø135 x 20 (z 90-110 en el conjunto) + disco de 8 mm con paso Ø62.
d, fresh = new_part("PG-10_Tapa_Reductor_R03.ipt"); cd = d.ComponentDefinition
if fresh:
    ring(cd, cd.WorkPlanes.Item(3), 0, 94.8, 67.5, 20, "Pared de la tapa")
    ring(cd, None, 20, 94.8, 31, 8, "Disco de la tapa", JOIN)
    sk = cd.Sketches.Add(cd.WorkPlanes.Item(3))
    to = lambda x, y: sk.ModelToSketchSpace(tg.CreatePoint(x / 10, y / 10, 0))
    circles(sk, [(85 * cos(radians(a)), 85 * sin(radians(a))) for a in range(0, 360, 60)], 9, to)
    cut_through(cd, sk, "Pasantes M8")
    material(d, "Aluminio 6061")
    d.PropertySets.Item("Design Tracking Properties").Item("Description").Value = "Tapa del reductor planetario"
d.Update(); d.Save2(True)

# 5. Puente PG-11: Ø16 x 92,2 con agujeros de rosca M8 (Ø6,8 x 15) en ambos extremos.
d, fresh = new_part("PG-11_Puente_Porta_R03.ipt"); cd = d.ComponentDefinition
if fresh:
    ring(cd, cd.WorkPlanes.Item(3), 0, 8, 0, 92.2, "Cuerpo del puente")
    for nm, z0, direc in (("Rosca M8 inferior", 0.0, POS), ("Rosca M8 superior", 92.2, NEG)):
        wp = cd.WorkPlanes.AddByPlaneAndOffset(cd.WorkPlanes.Item(3), f"{z0} mm"); wp.Visible = False
        sk = cd.Sketches.Add(wp)
        sk.SketchCircles.AddByCenterRadius(sk.ModelToSketchSpace(tg.CreatePoint(0, 0, z0 / 10)), .34)
        ed = cd.Features.ExtrudeFeatures.CreateExtrudeDefinition(sk.Profiles.AddForSolid(), CUT)
        ed.SetDistanceExtent("15 mm", direc)
        cd.Features.ExtrudeFeatures.Add(ed).Name = nm
    material(d, "Acero")
    d.PropertySets.Item("Design Tracking Properties").Item("Description").Value = "Puente entre placas del porta"
d.Update(); d.Save2(True)

# 6. Conjunto PG-00: tapa en z = 90 y puentes en z = -1,1.
a = app.Documents.Open(str(P / "PG-00_Planetario_R02.iam"), False)
occs = a.ComponentDefinition.Occurrences
names = [o.Name for o in occs]


def place(fname, label, x, y, z):
    if label in names:
        return
    m = tg.CreateMatrix()
    m.SetTranslation(tg.CreateVector(x / 10, y / 10, z / 10))
    o = occs.Add(str(P / fname), m)
    o.Name = label
    o.Grounded = True


place("PG-10_Tapa_Reductor_R03.ipt", "Tapa PG-10", 0, 0, 90)
for i, ang in enumerate(BR_ANG, 1):
    place("PG-11_Puente_Porta_R03.ipt", f"Puente PG-11 {i}", BR_R * cos(radians(ang)), BR_R * sin(radians(ang)), -1.1)
a.Update(); a.Save2(True)

# Interferencias de las piezas nuevas con el resto.
oc1 = app.TransientObjects.CreateObjectCollection()
oc2 = app.TransientObjects.CreateObjectCollection()
for o in a.ComponentDefinition.Occurrences:
    (oc1 if o.Name.startswith(("Tapa", "Puente", "Perno")) else oc2).Add(o)
res = a.ComponentDefinition.AnalyzeInterference(oc1, oc2)
print("interferencias:", res.Count)
for r in res:
    print("  ", r.OccurrenceOne.Name, "|", r.OccurrenceTwo.Name, round(r.Volume * 1000, 1), "mm3")
