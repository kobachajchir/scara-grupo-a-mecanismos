"""STEP simplificado del THK BNS 2525 (sin ranuras) con cotas del catalogo 515-1E. Uso: FreeCAD python.exe bns2525_step.py"""
import os, sys
sys.path.append(r'C:\Program Files\FreeCAD 1.1\bin')
sys.path.append(r'C:\Program Files\FreeCAD 1.1\lib')
import FreeCAD as App, Part, Import
V = App.Vector
H = os.path.dirname(os.path.abspath(__file__))
doc = App.newDocument('BNS2525')


def rev(n, rz):
    w = Part.makePolygon([V(r, 0, z) for r, z in rz + [rz[0]]])
    s = Part.Face(w).revolve(V(0, 0, 0), V(0, 0, 1), 360)
    return Part.makeSolid(s) if s.ShapeType != 'Solid' else s


def ag(s, rp, d, z0, h, n=6):
    import math
    for i in range(n):
        a = 2 * math.pi * i / n
        s = s.cut(Part.makeCylinder(d / 2, h + 2, V(rp * math.cos(a), rp * math.sin(a), z0 - 1)))
    return s


z = 215
t1 = ag(rev('t1', [(12.6, z), (29, z), (29, z + 9.5), (36, z + 9.5), (36, z + 44.5), (46, z + 44.5), (46, z + 52.5), (29, z + 52.5), (29, z + 65), (12.6, z + 65)]), 40.5, 5.5, z + 44.5, 8)
z = 60
t2 = ag(rev('t2', [(12.6, z), (26.5, z), (26.5, z + 13), (39, z + 13), (39, z + 19), (31, z + 19), (31, z + 68), (26.5, z + 68), (26.5, z + 71), (12.6, z + 71)]), 35, 4.5, z + 13, 6)
eje = Part.makeCylinder(12.5, 332, V(0, 0, 18)).fuse(Part.makeCylinder(10, 18)).cut(Part.makeCylinder(9, 350))
o = []
for n, s in (('Eje_BNS2525', eje), ('Tuerca_husillo', t1), ('Tuerca_estriada', t2)):
    x = doc.addObject('Part::Feature', n)
    x.Shape = s
    o.append(x)
    print(n, round(s.Volume, 1), s.isValid(), [round(k, 2) for k in (s.BoundBox.XLength, s.BoundBox.ZLength)])
doc.recompute()
Import.export(o, os.path.join(H, 'BNS2525_simplificado.step'))
