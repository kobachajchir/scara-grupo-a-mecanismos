ONLY_BOOK = "Reductor_Detalles_R03"
"""Cierre R03: detalles del reductor, subconjunto eje Z + gripper y planetario actualizado (mm).

Correr con run_inv.py. ONLY_BOOK limita a un libro; los .idw existentes se rehacen.
"""
import json
import sys
from pathlib import Path

HERE = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor")
ROOT = HERE.parents[1]
OUTPUT = HERE / "Planos_R03"
sys.path.insert(0, str(ROOT / ".agents/skills/fusion-technical-sheets/scripts"))
from inventor_sheets import build_document

R03, PG = HERE / "Diseno_R03", HERE / "Planetario_R02"
CAM = {"front": ([0, -100, 0], [0, 0, 1]), "top": ([0, 0, 100], [0, 1, 0]), "bottom": ([0, 0, -100], [0, 1, 0]),
       "iso": ([50, -100, 70], [0, 0, 1]), "right": ([100, 0, 0], [0, 0, 1])}


def view(name, model, x, y, scale, orientation="front", axes=(), functional=()):
    eye, up = CAM[orientation]
    out = {"id": name, "model": str(model), "position_mm": [x, y], "scale": scale, "eye": eye, "up": up,
           "dimensions": list(axes)}
    if functional:
        out["functional_dimensions"] = list(functional)
    if orientation == "iso":
        out["style"] = 32259
    return out


def dia(id_, pos, center, d):
    return {"id": id_, "kind": "diameter", "position_mm": pos,
            "geometry": [{"center_model_mm": list(center), "diameter_model_mm": d}]}


def sheet(code, title, views, notes=()):
    return dict(code=code, title=title, views=views, notes=list(notes))


def print_book(stem, title, sheets, source):
    config = {"project": title, "date": "06/12/2026", "source": source, "revision": "R03", "author": "Grupo A",
              "projection": "Primer diedro", "status": "ESTUDIO - COTAS FUNCIONALES Y AJUSTES",
              "page": {"format": "A4", "orientation": "landscape", "margin_mm": 8, "footer_mm": 30, "notes_mm": 13},
              "template": r"C:\Users\Public\Documents\Autodesk\Inventor 2027\Templates\es-ES\Metric\ISO.idw",
              "idw": str(OUTPUT / (stem + ".idw")), "pdf": str(OUTPUT / (stem + ".pdf")), "sheets": sheets}
    (OUTPUT / (stem + ".json")).write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    for p in (OUTPUT / (stem + ".idw"), OUTPUT / (stem + ".pdf")):
        if p.exists():
            for d in list(app.Documents):
                if d.FullFileName.lower() == str(p).lower():
                    d.Close(True)
            p.unlink()
    drawing, audit = build_document(app, config)
    print(f"{stem}: {len(audit['sheets'])} hojas", flush=True)


AJ = ("Ajustes: 6206 sobre solar Ø30 k5, alojamiento H7; pernos Ø17 k6 en placas H7 y en el aro interior del NA 6903; "
      "NA 6903 en el planeta Ø30 N7; corona centrada Ø189,6 h7 en la carcasa H7, 2 pasadores Ø8 m6 (ISO 8734); "
      "cubo PG-09 Ø35 H7 sobre A1 k6 con chaveta; espiga Ø20 j6 con chaveta 6 x 4 x 22.")
books = {
    "Reductor_Detalles_R03": ("SCARA / Reductor planetario", [
        sheet("PG-10 / PG-11 / PG-07", "Tapa, puentes del porta y perno con retención", [
            view("PG-10 Planta", PG / "PG-10_Tapa_Reductor_R03.ipt", 55, 140, .38, "top", ("x",),
                 (dia("tapa_paso", [100, 175], (0, 0, 0), 62), dia("tapa_taladro", [100, 110], (85, 0, 0), 9))),
            view("PG-10 Alzado", PG / "PG-10_Tapa_Reductor_R03.ipt", 55, 75, .38, "front", ("y",)),
            view("PG-10 Iso", PG / "PG-10_Tapa_Reductor_R03.ipt", 140, 135, .22, "iso"),
            view("PG-11 Alzado", PG / "PG-11_Puente_Porta_R03.ipt", 185, 105, .75, "front", ("x", "y")),
            view("PG-07 Alzado", PG / "PG-07_Perno_Planeta_R02.ipt", 235, 110, .6, "front", ("x", "y")),
            view("PG-07 Iso", PG / "PG-07_Perno_Planeta_R02.ipt", 268, 150, .35, "iso"),
        ], ("PG-10: Al 6061, pared Ø189,6/Ø135 x 20 y disco de 8 con paso Ø62 (cubo PG-09 Ø60); 6 x Ø9 en c. Ø170, comunes con la corona. "
            "PG-11 (3): acero, Ø16 x 92,2, M8 x 15 en ambos extremos, a r = 45 entre planetas, tornillos DIN 7984 M8 x 16 por Ø9 de las placas.",
            "PG-07 (3): Ø17 x 121,2 (espigas de 2 y 3), ranuras DIN 471-17 (Ø16,2 x 1,1) a ras de las placas. " + AJ)),
        sheet("PG-03 / PG-05", "Solar R03 con asiento del 6206 y corona con fijación", [
            view("PG-03 Alzado", PG / "PG-03_Solar_Eje_R02.ipt", 45, 110, .5, "front", ("x", "y")),
            view("PG-03 Desde abajo", PG / "PG-03_Solar_Eje_R02.ipt", 100, 150, .9, "bottom", (),
                 (dia("asiento", [132, 166], (0, 0, -35.1), 30),)),
            view("PG-03 Iso", PG / "PG-03_Solar_Eje_R02.ipt", 100, 88, .28, "iso"),
            view("PG-05 Planta", PG / "PG-05_Corona_R02.ipt", 200, 125, .36, "top", ("x",)),
        ], ("PG-03: SAE 4340; espiga Ø20 x 26 con chavetero 6 x 22 (t1 = 2,5); asiento Ø30 x 35,1 con 6206 entre z = -31,1 y -15,1 y ranuras DIN 471-30 (Ø28,6 x 1,6) a ambos lados; solar z = 13 x 90.",
            "PG-05: SAE 4340, corona z = 65; 6 x Ø9 en c. Ø170 para M8 x 130 clase 8.8 (tapa + corona a la carcasa, 25 N m) y 2 x Ø8 a 30° y 210° para pasadores. " + AJ)),
    ], "Inventor R03, geometria nativa"),
    "Eje_Z_Gripper_R03": ("SCARA / Eje Z", [
        sheet("Z-10", "Subconjunto eje Z + gripper", [
            view("Alzado", R03 / "Z-10_Subconjunto_EjeZ_Gripper_R03.iam", 70, 121, .15, "front", ("x", "y")),
            view("Perfil", R03 / "Z-10_Subconjunto_EjeZ_Gripper_R03.iam", 140, 121, .15, "right", ("x",)),
            view("Isometrica", R03 / "Z-10_Subconjunto_EjeZ_Gripper_R03.iam", 230, 121, .12, "iso"),
        ], ("Z-00 THK BNS 2525 (envolvente de catalogo, carrera de estudio) + GR-00 gripper 1L51090 en la posicion del montaje documental (Montaje_R01).",
            "Masa CAD 4,22 kg con densidades de Inventor, sin motores del eje Z (el calculo usa m_Zg = 5,92 kg). Interfaz husillo/gripper nominal.")),
    ], "Montaje documental R01 + gripper R03"),
}

only = globals().get("ONLY_BOOK")
for name, args in books.items():
    if only and only != name:
        continue
    try:
        print_book(name, *args)
    except Exception:
        import traceback
        traceback.print_exc()
