# -*- coding: utf-8 -*-
"""Brida D1 para el estudio de agujeros: revolucion + seis pasos Ø11 + arandela Ø21x2 bajo cada cabeza + pie del cordon (anillo de 6 mm).
Las arandelas y el pie son resaltos: dan caras propias para cargar y apoyar (dividir caras hacia caer a Inventor)."""
import json
import os
from math import cos, pi, sin
import win32com.client as w

HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, '../geometria_columna.json'), encoding='utf-8'))
DEST = os.path.join(HERE, 'FEM_02_Brida_D1_agujeros.ipt').replace('/', '\\')
app = w.GetActiveObject('Inventor.Application')
tg = app.TransientGeometry
doc = app.Documents.Add(12290, app.FileManager.GetTemplateFile(12290), True)
doc.UnitsOfMeasure.LengthUnits = 11269
p = doc.ComponentDefinition
e, ro = G['espesor_D1_mm'], G['diametro_exterior_tubo_mm'] / 2
ri, rb, leg = G['diametro_interior_tubo_mm'] / 2, G['diametro_brida_D1_mm'] / 2, G['cateto_cordon_mm']
sk = p.Sketches.Add(p.WorkPlanes.Item(2))          # plano XZ
pts = ((ri, 0), (rb, 0), (rb, e), (ro + leg, e), (ro + leg, e + 3), (ro, e + 3), (ro, e), (ri, e))
v = [sk.ModelToSketchSpace(tg.CreatePoint(r / 10, 0, z / 10)) for r, z in pts]
L = sk.SketchLines
a = L.AddByTwoPoints(v[0], v[1])
ini = a.StartSketchPoint
for q in v[2:]:
    a = L.AddByTwoPoints(a.EndSketchPoint, q)
L.AddByTwoPoints(a.EndSketchPoint, ini)
p.Features.RevolveFeatures.AddFull(sk.Profiles.AddForSolid(), p.WorkAxes.Item(3), 20481).Name = 'Brida con pie de cordon'
sk.Visible = False
pl = p.WorkPlanes.AddByPlaneAndOffset(p.WorkPlanes.Item(3), e / 10)
pl.Visible = False


def circulos(d):
    s = p.Sketches.Add(pl)
    for i in range(6):
        t = pi * i / 3
        q = s.ModelToSketchSpace(tg.CreatePoint(13 * cos(t), 13 * sin(t), e / 10))
        s.SketchCircles.AddByCenterRadius(q, d / 20)
    return s


s = circulos(21)
p.Features.ExtrudeFeatures.AddByDistanceExtent(s.Profiles.AddForSolid(), .2, 20993, 20481).Name = 'Arandelas 21x2'
s.Visible = False
s = circulos(G['diametro_paso_perno_mm'])
f = p.Features.ExtrudeFeatures.AddByThroughAllExtent(s.Profiles.AddForSolid(), 20995, 20482)
f.Name = 'Seis pasos 11'
s.Visible = False
s = circulos(12)                                    # la arandela no toca la pared del paso: la carga de rodamiento actua sobre 25 mm
p.Features.ExtrudeFeatures.AddByDistanceExtent(s.Profiles.AddForSolid(), .2, 20993, 20482).Name = 'Paso arandela 12'
s.Visible = False
for lib in app.AssetLibraries:
    for m in lib.MaterialAssets:
        if m.DisplayName.lower() in ('acero, suave', 'steel, mild'):
            base = m
n = base.CopyTo(doc)
n2 = n.Duplicate('SAE1045 FEM')
E, nu = 19500 * 9806.65, .29
for x in n2.PhysicalPropertiesAsset:
    k = x.Name
    val = E if 'Young_modulus' in k else nu if 'Poisson' in k else E / 2 / (1 + nu) if 'Shear_modulus' in k else 33 * 9806.65 if 'yield' in k else None
    if val is not None:
        x.Value = val
doc.ActiveMaterial = n2
doc.Update()
doc.SaveAs(DEST, False)
print(doc.FullFileName, doc.ActiveMaterial.DisplayName)
for b in p.SurfaceBodies:
    print('cuerpos', p.SurfaceBodies.Count, 'volumen', round(b.Volume(1e-4) * 1000, 1))
    for fc in b.Faces:
        r = fc.Evaluator.RangeBox
        print(fc.TransientKey, fc.SurfaceType, [round(c * 10, 2) for c in (r.MinPoint.X, r.MinPoint.Y, r.MinPoint.Z, r.MaxPoint.X, r.MaxPoint.Y, r.MaxPoint.Z)], round(fc.Evaluator.Area * 100, 1))
