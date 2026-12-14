"""Libros A4 R03: eslabones, bujes de motor, eje Z y planetario + porta (dimensiones en mm)."""
import json
import sys
from pathlib import Path

HERE = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor")
ROOT = HERE.parents[1]
OUTPUT = HERE / "Planos_R03"
OUTPUT.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT / ".agents/skills/fusion-technical-sheets/scripts"))
from inventor_sheets import build_document

R03 = HERE / "Diseno_R03"
MONT = HERE / "Montaje_R01"
PG = HERE / "Planetario_R02"


def view(name, model, x, y, scale, orientation="front", axes=(), **extra):
    cameras = {"front": ([0, -100, 0], [0, 0, 1]), "top": ([0, 0, 100], [0, 1, 0]), "iso": ([50, -100, 70], [0, 0, 1]), "right": ([100, 0, 0], [0, 0, 1])}
    eye, up = cameras[orientation]
    out = {"id": name, "model": str(model), "position_mm": [x, y], "scale": scale, "eye": eye, "up": up,
           "dimensions": list(axes)}
    if orientation == "iso":
        out["style"] = 32259
    return dict(out, **extra)


def sheet(code, title, views, notes=()):
    return dict(code=code, title=title, views=views, notes=list(notes))


def mm_template():
    return r"C:\Users\Public\Documents\Autodesk\Inventor 2027\Templates\es-ES\Metric\ISO.idw"


def print_book(stem, title, sheets, source, revision="R03"):
    config = {"project": title, "date": "04/12/2026", "source": source, "revision": revision, "author": "Grupo A",
              "projection": "Primer diedro", "status": "ESTUDIO - COTAS NOMINALES",
              "page": {"format": "A4", "orientation": "landscape", "margin_mm": 8, "footer_mm": 30, "notes_mm": 13},
              "template": mm_template(), "idw": str(OUTPUT / (stem + ".idw")), "pdf": str(OUTPUT / (stem + ".pdf")), "sheets": sheets}
    (OUTPUT / (stem + ".json")).write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    drawing, audit = build_document(app, config)
    print(f"{stem}: {len(audit['sheets'])} hojas", flush=True)


books = {
    "Eslabones_R03": ("SCARA / Eslabones", [
        sheet("BR-01 / BR-02", "Eslabones 1 y 2 R03", [
            view("BR-01 Planta", R03 / "BR-01_Eslabon1_R03.ipt", 76, 158, 0.22, "top", ("x", "y")),
            view("BR-01 Alzado", R03 / "BR-01_Eslabon1_R03.ipt", 76, 106, 0.22, "front", ("y",)),
            view("BR-01 Iso", R03 / "BR-01_Eslabon1_R03.ipt", 76, 74, 0.1, "iso"),
            view("BR-02 Planta", R03 / "BR-02_Eslabon2_R03.ipt", 224, 158, 0.33, "top", ("x", "y")),
            view("BR-02 Alzado", R03 / "BR-02_Eslabon2_R03.ipt", 224, 106, 0.33, "front", ("y",)),
            view("BR-02 Iso", R03 / "BR-02_Eslabon2_R03.ipt", 224, 74, 0.15, "iso"),
        ], ("BR-01: Al 7075-T6, 475 entre ejes, 150 x 40, R25; asientos 62 x 18 (A1) y 47 x 14 (A2); 7,885 kg, pared minima 15,0.",
            "BR-02: Al 7075-T6, 275 entre ejes, 125 x 33, R25; paso 20 en A2; asiento 72 x 12; 3,1625 kg, pared minima 15,0.")),
    ], "Diseno R03 en milimetros", "R03"),
    "Bujes_Motor_R03": ("SCARA / Buje de motor", [
        sheet("BM-01 / MOT-REF", "Buje de alojamiento y motor de referencia", [
            view("BM-01 Planta", R03 / "BM-01_Buje_Motor_R03.ipt", 55, 145, 0.25, "top", ("x",)),
            view("BM-01 Alzado", R03 / "BM-01_Buje_Motor_R03.ipt", 55, 78, 0.25, "front", ("y",)),
            view("BM-01 Iso", R03 / "BM-01_Buje_Motor_R03.ipt", 135, 140, 0.15, "iso"),
            view("MOT Planta", R03 / "MOT-REF_Motor_clase180_R03.ipt", 255, 140, 0.28, "top", ("x",)),
            view("MOT Alzado", R03 / "MOT-REF_Motor_clase180_R03.ipt", 195, 115, 0.24, "front", ("y",)),
            view("MOT Iso", R03 / "MOT-REF_Motor_clase180_R03.ipt", 135, 84, 0.14, "iso"),
        ], ("BM-01: Al 6061-T6; centraje 114,3; cuello 150 (pared 17,85 > 15); brida 280 x 22; h 60; 4 x 13,5 en c. 200; 6 x 11 en c. 230.",
            "MOT-REF: motor generico de catalogo, brida 180 x 180 x 22; centraje 114,3 x 12; cuerpo 85 x 160. Hipotesis a reemplazar por la hoja de datos.")),
    ], "Diseno R03 en milimetros", "R03"),
    "Planetario_Porta_R03": ("SCARA / Planetario y porta", [
        sheet("PG-00 / PG-06", "Planetario 6:1, porta y perno", [
            view("PG-00 Planta", PG / "PG-00_Planetario_R02.iam", 62, 148, 0.38, "top"),
            view("PG-00 Alzado", PG / "PG-00_Planetario_R02.iam", 62, 84, 0.2, "front"),
            view("PG-00 Iso", PG / "PG-00_Planetario_R02.iam", 125, 95, 0.2, "iso"),
            view("PG-06 Planta", PG / "PG-06_Porta_Planetas_R02.ipt", 190, 160, 0.35, "right", ("y",)),
            view("PG-09 Alzado", PG / "PG-09_Porta_Superior_R03.ipt", 190, 86, 0.36, "front", ("x", "y")),
            view("Perno", PG / "PG-07_Perno_Planeta_R02.ipt", 265, 120, 0.6, "front", ("y",)),
        ], ("PG-00: modulo 2; cara 90; entrecentro 39; 3 planetas; z = 13, 26 y 65; SAE 4340. Porta de dos placas: pernos biapoyados; 6206 bajo la placa inferior.",
            "PG-06 / PG-09: placas 115 x 12 SAE 4140, 3 x 17 en c. 78 y 3 x 9 (puentes PG-11) a r 45; PG-06 paso 36; PG-09 cubo 60 x 25, agujero 35 (A1). Perno 17 x 121,2 con DIN 471; tapa PG-10.")),
    ], "Geometria nativa de Design Accelerator", "R03"),
    "Planetario_Componentes_R03": ("SCARA / Planetario 6:1", [
        dict(sheet("PG-04 / PG-03 / PG-05 / PG-00", "Planeta, solar, corona y conjunto", [
            view("Planeta Planta", PG / "PG-04_Planeta_R02.ipt", 50, 246, 0.32, "top", ()),
            view("Planeta Alzado", PG / "PG-04_Planeta_R02.ipt", 105, 246, 0.32, "front", ("y",)),
            view("Planeta Render", PG / "PG-04_Planeta_R02.ipt", 162, 246, 0.3, "iso"),
            view("Solar Planta", PG / "PG-03_Solar_Eje_R02.ipt", 50, 190, 0.24, "top", ()),
            view("Solar Alzado", PG / "PG-03_Solar_Eje_R02.ipt", 105, 190, 0.24, "front", ("y",)),
            view("Solar Render", PG / "PG-03_Solar_Eje_R02.ipt", 162, 190, 0.25, "iso"),
            view("Corona Planta", PG / "PG-05_Corona_R02.ipt", 50, 136, 0.25, "top", ()),
            view("Corona Alzado", PG / "PG-05_Corona_R02.ipt", 105, 136, 0.25, "front", ("y",)),
            view("Corona Render", PG / "PG-05_Corona_R02.ipt", 162, 136, 0.2, "iso"),
            view("Conjunto Planta", PG / "PG-00_Planetario_R02.iam", 50, 82, 0.22, "top", ()),
            view("Conjunto Alzado", PG / "PG-00_Planetario_R02.iam", 105, 82, 0.22, "front", ()),
            view("Conjunto Render", PG / "PG-00_Planetario_R02.iam", 162, 82, 0.2, "iso"),
        ], ("De arriba abajo: planeta z=26 (bore 30, 3 x NA 6903-XL), solar z=13 con eje, corona interna z=65 y conjunto con 3 planetas y porta de dos placas.",
            "Modulo 2, alfa 20 gr, ancho de cara 90, entrecentro 39. SAE 4340 de 400 HB (Sc 1088 MPa).")), page={"orientation": "portrait"}),
    ], "Geometria nativa de Design Accelerator", "R03"),
}
only = globals().get("ONLY_BOOK")
errors = []
for name, args in books.items():
    if (only and only != name) or (OUTPUT / (name + ".idw")).exists():
        continue
    try:
        print_book(name, *args)
    except Exception as error:
        import traceback
        traceback.print_exc()
        errors.append(f"{name}: {error}")
if errors:
    raise RuntimeError("\n".join(errors))
