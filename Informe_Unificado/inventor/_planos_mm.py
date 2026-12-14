"""Rehace en mm (plantilla ISO métrica) las láminas de columna y gripper, y la del porta R03."""
import os
import runpy
from pathlib import Path

HERE = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor")
OUT = HERE / "Planos_R03"
for d in list(app.Documents):
    if d.DocumentType == 12292:  # dibujos abiertos
        d.Close(True)

# Definiciones de crear_planos.py sin construir nada.
g = runpy.run_path(str(HERE / "crear_planos.py"), init_globals={"app": app, "tg": tg, "ONLY_BOOK": "__ninguno__"}, run_name="defs")
from inventor_sheets import build_document  # noqa: E402  (ruta agregada por crear_planos.py)


# Escala normalizada por pieza en GR-01..04 para que llene su celda (antes, 0,28 fijo para todas).
STD = (5, 2, 1, 0.5, 0.4, 0.25, 0.2)
for sh in g["gripper_sheets"][1:]:
    vs = sh["views"]
    cell_w = 60 if len(vs) == 8 else 78
    for planta, alzado in zip(vs[0::2], vs[1::2]):
        doc = app.Documents.Open(planta["model"], False)
        rb = doc.ComponentDefinition.RangeBox
        dx, dy, dz = ((rb.MaxPoint.X - rb.MinPoint.X) * 10, (rb.MaxPoint.Y - rb.MinPoint.Y) * 10,
                      (rb.MaxPoint.Z - rb.MinPoint.Z) * 10)
        doc.Close(True)
        s = next(k for k in STD if max(dx, 1) * k <= cell_w - 14 and max(dy, dz) * k <= 44)
        planta["scale"] = alzado["scale"] = s
        print(sh["code"], planta["label"], round(dx), round(dy), round(dz), "->", s, flush=True)

TEMPLATE =r"C:\Users\Public\Documents\Autodesk\Inventor 2027\Templates\es-ES\Metric\ISO.idw"
books = {"Columna_R03": ("SCARA / Columna", g["columns"], "Columna R01 de Ø203. Guía 3"),
         "Gripper_R03": ("SCARA / Gripper", g["gripper_sheets"], "Etapa 7. Gripper 1L51090 reforzado")}
only = globals().get("ONLY_BOOK")
for stem, (title, sheets, source) in books.items():
    if only and only != stem:
        continue
    for e in (".idw", ".pdf"):
        if (OUT / (stem + e)).exists():
            os.remove(OUT / (stem + e))
    config = {"project": title, "date": "04/12/2026", "source": source, "revision": "R03", "author": "Grupo A",
              "projection": "Primer diedro", "status": "ESTUDIO - COTAS NOMINALES",
              "page": {"format": "A4", "orientation": "landscape", "margin_mm": 8, "footer_mm": 30, "notes_mm": 13},
              "template": TEMPLATE, "idw": str(OUT / (stem + ".idw")), "pdf": str(OUT / (stem + ".pdf")), "sheets": sheets}
    drawing, audit = build_document(app, config)
    print(stem, len(audit["sheets"]), "hojas", flush=True)

if not only or only == "Planetario_Porta_R03":
    for e in (".idw", ".pdf"):
        if (OUT / ("Planetario_Porta_R03" + e)).exists():
            os.remove(OUT / ("Planetario_Porta_R03" + e))
    runpy.run_path(str(HERE / "crear_planos_r03.py"), init_globals={"app": app, "tg": tg, "ONLY_BOOK": "Planetario_Porta_R03"}, run_name="__main__")
