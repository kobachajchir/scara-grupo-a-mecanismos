"""R03: porta de dos placas con pernos biapoyados, 6206 reubicado y materiales (correr con run_inv.py)."""
from pathlib import Path

P = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02")
lib = app.ActiveMaterialLibrary


def doc(name):
    return app.Documents.Open(str(P / name), False)


def material(d, name):
    asset = None
    for a in d.MaterialAssets:
        if a.DisplayName == name:
            asset = a
    if asset is None:
        asset = lib.MaterialAssets.Item(name).CopyTo(d)
    d.ActiveMaterial = asset


GAP, T, B, HUB_D, HUB_L, BORE = 1.1, 12.0, 90.0, 60.0, 25.0, 35.0
z_low = -(GAP + T)                 # -13,1
z_up = B + GAP                     # 91,1
pin_len = (z_up + T) - z_low       # 116,2

# 1. Placa inferior PG-06: paso central para el eje solar (Ø36) y material.
low = doc("PG-06_Porta_Planetas_R02.ipt")
low.ComponentDefinition.Parameters.Item("d10").Expression = "36 mm"
material(low, "Acero, aleación")
low.Update(); low.Save()

# 2. Placa superior PG-09: copia de la inferior + cubo de salida a A1 (Ø60 x 25, agujero Ø35).
up_path = P / "PG-09_Porta_Superior_R03.ipt"
if not up_path.exists():
    low.SaveAs(str(up_path), True)
up = doc(up_path.name)
cd = up.ComponentDefinition
cd.Parameters.Item("d10").Expression = f"{BORE} mm"
if not any(f.Name == "Cubo de salida A1" for f in cd.Features):
    wp = cd.WorkPlanes.AddByPlaneAndOffset(cd.WorkPlanes.Item(1), f"{T} mm")
    wp.Visible = False
    sk = cd.Sketches.Add(wp)
    sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(0, 0), HUB_D / 20)
    sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(0, 0), BORE / 20)
    ext = cd.Features.ExtrudeFeatures.AddByDistanceExtent(sk.Profiles.AddForSolid(), f"{HUB_L} mm", 20993, 20481)
    ext.Name = "Cubo de salida A1"
up.PropertySets.Item("Design Tracking Properties").Item("Part Number").Value = "PG-09_Porta_Superior_R03"
material(up, "Acero, aleación")
up.Update(); up.Save()
rb = cd.RangeBox
print("PG-09 X", round(rb.MinPoint.X * 10, 1), round(rb.MaxPoint.X * 10, 1))

# 3. Pernos biapoyados entre placas.
pin = doc("PG-07_Perno_Planeta_R02.ipt")
pin.ComponentDefinition.Parameters.Item("d0").Expression = f"{pin_len:.1f} mm"
material(pin, "Acero, aleación")
pin.Update(); pin.Save()

# 4. Engranajes y rodamientos.
for n, m in (("PG-03_Solar_Eje_R02.ipt", "Acero, aleación"), ("PG-04_Planeta_R02.ipt", "Acero, aleación"),
             ("PG-05_Corona_R02.ipt", "Acero, aleación"), ("INA_NA6903_Envolvente.ipt", "Acero"),
             ("FAG_6206_Envolvente.ipt", "Acero")):
    d = doc(n); material(d, m); d.Update(); d.Save()

# 5. Conjunto: 6206 por debajo de la placa inferior y placa superior en z = 91,1.
asm = doc("PG-00_Planetario_R02.iam")
occs = asm.ComponentDefinition.Occurrences
for o in occs:
    if o.Name.startswith("6206"):
        m = o.Transformation
        m.SetCell(3, 4, (z_low - 2.0 - 16.0) / 10)   # cara superior 2 mm debajo de la placa
        o.Transformation = m
    if o.Name.startswith("Porta planetas"):
        o.Name = "Porta inferior PG-06"
        base = o.Transformation
if not any(o.Name.startswith("Porta superior") for o in occs):
    m = base.Copy() if hasattr(base, "Copy") else base
    m.SetCell(3, 4, z_up / 10)
    new = occs.Add(str(up_path), m)
    new.Name = "Porta superior PG-09"
    new.Grounded = True
asm.Update(); asm.Save()

def bb(o):
    r = o.RangeBox
    return [round(v * 10, 1) for v in (r.MinPoint.Z, r.MaxPoint.Z)]
for o in occs:
    if o.Name.startswith(("Porta", "Perno de planeta 1", "6206", "Solar")):
        print(o.Name, bb(o))

# 6. Interferencias.
col = app.TransientObjects.CreateObjectCollection()
for o in occs:
    col.Add(o)
res = asm.ComponentDefinition.AnalyzeInterference(col)
print("interferencias", res.Count)
for i in range(1, res.Count + 1):
    r = res.Item(i)
    print("  ", r.OccurrenceOne.Name, "<>", r.OccurrenceTwo.Name, round(r.Volume * 1000, 1), "mm3")
