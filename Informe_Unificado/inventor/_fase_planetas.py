"""Busca el giro de cada planeta sobre su eje que elimina el solape de dientes con solar y corona."""
import math
from pathlib import Path

P = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Planetario_R02")
asm = app.Documents.Open(str(P / "PG-00_Planetario_R02.iam"), False)
occs = asm.ComponentDefinition.Occurrences
get = {o.Name: o for o in occs}
solar, corona = get["Solar integral 13 dientes"], get["Corona interna 65 dientes"]


def overlap(pl):
    col = app.TransientObjects.CreateObjectCollection()
    for o in (pl, solar, corona):
        col.Add(o)
    res = asm.ComponentDefinition.AnalyzeInterference(col)
    return sum(res.Item(i).Volume for i in range(1, res.Count + 1)) * 1000


for k in (1, 2, 3):
    pl = get[f"Planeta {k} - 26 dientes"]
    m0 = pl.Transformation
    cx, cy = m0.Cell(1, 4), m0.Cell(2, 4)
    best = (overlap(pl), 0.0)
    for step in range(1, 26):
        ang = math.radians(360 / 26 / 26 * step)
        rot = tg.CreateMatrix()
        rot.SetToRotation(ang, tg.CreateVector(0, 0, 1), tg.CreatePoint(cx, cy, 0))
        m = m0.Copy(); m.PreMultiplyBy(rot)
        pl.Transformation = m
        v = overlap(pl)
        if v < best[0] - 1e-6:
            best = (v, math.degrees(ang))
        if v < 1e-6:
            break
    rot = tg.CreateMatrix()
    rot.SetToRotation(math.radians(best[1]), tg.CreateVector(0, 0, 1), tg.CreatePoint(cx, cy, 0))
    m = m0.Copy(); m.PreMultiplyBy(rot)
    pl.Transformation = m
    print(f"Planeta {k}: giro {best[1]:.2f} gr, solape {best[0]:.2f} mm3", flush=True)
asm.Update(); asm.Save()
col = app.TransientObjects.CreateObjectCollection()
for o in occs:
    col.Add(o)
res = asm.ComponentDefinition.AnalyzeInterference(col)
print("interferencias totales", res.Count, [(res.Item(i).OccurrenceOne.Name, res.Item(i).OccurrenceTwo.Name, round(res.Item(i).Volume * 1000, 2)) for i in range(1, res.Count + 1)])
