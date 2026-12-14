"""Modelo de estudio modal en Inventor: columna + eslabones R03 + uniones de rigidez equivalente + masa del conjunto Z/gripper.

Las articulaciones se representan por barras de torsion de igual rigidez (GJ/L = k) que las del modelo analitico:
k_A1 = 76 530 N m/rad (arbol y planetario) y k_A2 = 2 721 N m/rad (correa). La masa movil m_ZG = 5,918 kg se
representa por un cilindro de acero sobre el extremo del eslabon 2.
"""
import json
from math import pi
from pathlib import Path

ROOT = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado")
R03 = ROOT / "inventor/Diseno_R03"
OUT = R03 / "Modal"
OUT.mkdir(exist_ok=True)
B = json.loads((ROOT / "calculo/resultados.json").read_text(encoding="utf-8"))["base"]
E, NU = 191230.0, 0.29
G = E / (2 * (1 + NU))  # MPa
MM = 11269


def P(x, y):
    return tg.CreatePoint2d(x / 10, y / 10)


def mkpart(number, layers, steel=True):
    doc = app.Documents.Add(12290, app.FileManager.GetTemplateFile(12290), False)
    doc.UnitsOfMeasure.LengthUnits = MM
    doc.PropertySets.Item("Design Tracking Properties").Item("Part Number").Value = number
    part = doc.ComponentDefinition
    for z, diameter, height in layers:
        plane = part.WorkPlanes.Item(3)
        if z:
            plane = part.WorkPlanes.AddByPlaneAndOffset(plane, z / 10)
            plane.Visible = False
        s = part.Sketches.Add(plane)
        s.Name = f"Perfil {z}"
        s.SketchCircles.AddByCenterRadius(P(0, 0), diameter / 20)
        f = part.Features.ExtrudeFeatures.AddByDistanceExtent(s.Profiles.AddForSolid(), f"{height} mm", 20993, 20481)
        f.Name = f"Cuerpo {z}"
    for lib in (app.AssetLibraries.Item(i) for i in range(1, app.AssetLibraries.Count + 1)):
        for k in range(1, lib.MaterialAssets.Count + 1):
            a = lib.MaterialAssets.Item(k)
            if "1045" in (a.DisplayName or ""):
                doc.ActiveMaterial = a.CopyTo(doc)
                break
        else:
            continue
        break
    doc.Update2(False)
    path = OUT / (number + ".ipt")
    doc.SaveAs(str(path), False)
    return str(path), part.MassProperties.Mass


def rod_diameter(k, length):
    """k [N m/rad], length [mm] -> d [mm] con J = k L / G."""
    J = k * (length / 1000) / (G * 1e6)
    return (32 * J / pi) ** 0.25 * 1000


# Geometria (mm) tomada del montaje SCARA R02
z_plate0, t_plate = 270.0, 10.0      # placa de acople sobre la brida D2 (representa la caja del planetario)
z_link1 = 400.0                       # cara inferior del eslabon 1
t_fl1 = 4.0                           # brida de la barra A1 bajo el eslabon 1
L1 = z_link1 - t_fl1 - (z_plate0 + t_plate)
d1 = rod_diameter(B["k1"], L1)
z_seat2 = 440.0 - 14.0                # fondo del asiento Ø47 en el eslabon 1
t_fl2 = 2.0
z_link2 = 465.0
L2 = (z_link2 - t_fl2) - (z_seat2 + t_fl2)
d2 = rod_diameter(2720.8613, L2)      # k2 del modelo
parts = {}
parts["MD-01_Placa_acople_A1"] = mkpart("MD-01_Placa_acople_A1", [(0, 250, t_plate)])
parts["MD-02_Barra_A1_eq"] = mkpart("MD-02_Barra_A1_eq", [(0, d1, L1)])
parts["MD-03_Brida_A1"] = mkpart("MD-03_Brida_A1", [(0, 80, t_fl1)])
parts["MD-04_Brida_A2_inf"] = mkpart("MD-04_Brida_A2_inf", [(0, 44, t_fl2)])
parts["MD-05_Barra_A2_eq"] = mkpart("MD-05_Barra_A2_eq", [(0, d2, L2)])
parts["MD-06_Brida_A2_sup"] = mkpart("MD-06_Brida_A2_sup", [(0, 50, t_fl2)])
m_total = B["mZG"]
rho = 7.85e-6
Dm = 92.0
hm = m_total / rho / (pi * Dm ** 2 / 4)
parts["MD-07_Masa_ZG"] = mkpart("MD-07_Masa_ZG", [(0, Dm, round(hm, 2))])

asm = app.Documents.Add(12291, app.FileManager.GetTemplateFile(12291), False)
asm.UnitsOfMeasure.LengthUnits = MM
cd = asm.ComponentDefinition


def place(path, x=0.0, y=0.0, z=0.0, name=None):
    m = tg.CreateMatrix()
    m.SetTranslation(tg.CreateVector(x / 10, y / 10, z / 10), False)
    o = cd.Occurrences.Add(path, m)
    o.Grounded = True
    if name:
        o.Name = name
    return o


place(str(ROOT / "inventor/Columna_R01/CL-00_Columna_GrupoA.iam"), name="Columna")
place(parts["MD-01_Placa_acople_A1"][0], z=z_plate0, name="Placa acople A1")
place(parts["MD-02_Barra_A1_eq"][0], z=z_plate0 + t_plate, name="Barra A1 equivalente")
place(parts["MD-03_Brida_A1"][0], z=z_link1 - t_fl1, name="Brida A1")
place(str(R03 / "BR-01_Eslabon1_R03.ipt"), z=z_link1, name="Eslabon 1")
place(parts["MD-04_Brida_A2_inf"][0], x=475, z=z_seat2, name="Brida A2 inferior")
place(parts["MD-05_Barra_A2_eq"][0], x=475, z=z_seat2 + t_fl2, name="Barra A2 equivalente")
place(parts["MD-06_Brida_A2_sup"][0], x=475, z=z_link2 - t_fl2, name="Brida A2 superior")
place(str(R03 / "BR-02_Eslabon2_R03.ipt"), x=475, z=z_link2, name="Eslabon 2")
place(parts["MD-07_Masa_ZG"][0], x=750, z=z_link2 + 33, name="Masa Z y gripper")
asm.Update2(False)
path = OUT / "MOD-00_Modal_SCARA_R03.iam"
asm.SaveAs(str(path), False)
res = dict(ruta=str(path), L1=L1, d1=d1, L2=L2, d2=d2, G_MPa=G, m_masa=m_total, h_masa=hm,
           masa_total_kg=cd.MassProperties.Mass)
(OUT / "modal_modelo.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
print(json.dumps(res))
