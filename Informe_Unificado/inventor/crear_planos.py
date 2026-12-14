"""Libros A4 de la revisión R01 para el informe unificado."""
import json
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUT = HERE / "Planos_R01"
OUTPUT.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT / ".agents/skills/fusion-technical-sheets/scripts"))
from inventor_sheets import build_document

COL = HERE / "Columna_R01"
BRAZO = HERE / "Brazo_R01"
GRP = ROOT / "Gripper" / "Gripper_1M" / "Modelo_3D"


def view(name, model, x, y, scale, orientation="front", axes=(), **extra):
    cameras = {
        "front": ([0, -100, 0], [0, 0, 1]),
        "top": ([0, 0, 100], [0, 1, 0]),
        "iso": ([50, -100, 70], [0, 0, 1]),
    }
    eye, up = cameras[orientation]
    output = {
        "id": name, "model": str(model), "position_mm": [x, y], "scale": scale,
        "eye": eye, "up": up, "dimensions": list(axes),
    }
    if orientation == "iso":
        output["style"] = 32259
    return dict(output, **extra)


def section(name, parent, x, y, scale, **extra):
    return {
        "id": name, "section_name": name[0], "section_of": parent, "label": name,
        "position_mm": [x, y], "scale": scale, "section_align": False, **extra,
    }


def sheet(code, title, views, notes=()):
    return dict(code=code, title=title, views=views, notes=list(notes))


def print_book(stem, title, sheets, source, revision="R01"):
    config = {
        "project": title, "date": "01/12/2026", "source": source,
        "revision": revision, "author": "Grupo A", "projection": "Primer diedro", "status": "ESTUDIO - COTAS NOMINALES",
        "page": {"format": "A4", "orientation": "landscape", "margin_mm": 8, "footer_mm": 30, "notes_mm": 13},
        "idw": str(OUTPUT / (stem + ".idw")), "pdf": str(OUTPUT / (stem + ".pdf")),
        "sheets": sheets,
    }
    (OUTPUT / (stem + ".json")).write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    drawing, audit = build_document(app, config)
    print(f"{stem}: {len(audit['sheets'])} hojas", flush=True)


column = COL / "CL-00_Columna_GrupoA.iam"
columns = [
    sheet("CL-00", "Columna y juntas D1/D2", [
        view("Alzado", column, 61, 124, .25, axes=("y",)),
        section("A-A", "Alzado", 155, 124, .25),
        view("Isométrica", column, 244, 122, .16, "iso"),
    ], ("Ø203 / Ø183 x 217 tubo; 2 filetes a 6 mm de cateto.", "D1: 6 x Ø11 sobre Ø260. D2: 6 x Ø11 sobre Ø240. Acotar roscas y arandelas al seleccionar fijaciones.")),
    sheet("CL-01", "Tubo y bridas de la columna", [
        view("CL-01 Tubo", COL / "CL-01_Tubo.ipt", 47, 122, .25, axes=("x", "y")),
        view("CL-02 Brida D1", COL / "CL-02_Brida_D1.ipt", 145, 123, .22, "top", ("x",)),
        view("CL-03 Brida D2", COL / "CL-03_Brida_D2.ipt", 240, 123, .22, "top", ("x",)),
    ], ("CL-01: Ø183 interior. CL-02: espesor 25, Ø183 interior. CL-03: espesor 13, Ø183 interior.",
        "Pernos espaciados 60°. Los centros y los diámetros se toman del modelo R01.")),
    sheet("CL-02", "Fundación y detalle del cordón", [
        view("CL-04 Fundación", COL / "CL-04_Fundacion.ipt", 92, 125, .25, "top", ("x", "y")),
        view("CL-05 Cordon", COL / "CL-05_Cordon.ipt", 214, 125, .33, "top", ("x",)),
    ], ("CL-04: 350 x 350 x 15 mm; paso Ø100, R50 en esquinas y 6 x Ø11 en Ø260.",
        "CL-05: sección triangular 6 x 6, raíz en Ø203. Representación geométrica del filete.")),
]

arms = []
for index, (file, center) in enumerate((("BR-01_Eslabon1", 82), ("BR-02_Eslabon2", 224)), 1):
    path = BRAZO / (file + ".ipt")
    arms.append(view(f"BR-0{index} Planta", path, center, 140, .20, "top", ("x", "y")))
    arms.append(view(f"BR-0{index} Alzado", path, center, 77, .20, axes=("y",)))
arm_sheet = sheet("BR-01", "Eslabones 1 y 2", arms, (
    "BR-01: 475 entre ejes, asientos Ø62 x 18 y Ø47 x 14, pasos Ø37 y Ø22.",
    "BR-02: 275 entre ejes, paso Ø20 y asiento Ø72 x 12 con paso Ø62. Al 7075-T6.",
))

grip = GRP / "Gripper_1_millon_Refuerzo_Experimental.iam"
gripper_sheets = [
    sheet("GR-00", "Gripper 1L51090 y sección del mecanismo", [
        view("Alzado", grip, 51, 122, .29),
        section("A-A", "Alzado", 131, 122, .29),
        section("B-B", "Alzado", 231, 117, .45, section_axis="horizontal",
                section_through_mm=[0, 0, 110], section_depth_mm=10),
    ], ("B-B horizontal, z=110 mm desde el origen del CAD; profundidad 10 mm.",
        "Gripper documentado en reposo. Resorte 1L51090 representado por envolvente.")),
]
groups = (
    ("GR-01", "Piezas del sistema de apriete",
     ("Mordaza_1L51090_Refuerzo", "Zapata_Contacto_Acero", "Lengueta_Acero", "Arandela_1L51090_Refuerzo")),
    ("GR-02", "Conos, tirante y guía",
     ("Cono_Bloqueo_Compacto", "Cono_Desbloqueo_Compacto", "Tirante_1L51090", "Guia_1L51090")),
    ("GR-03", "Soporte y guiado de mordazas",
     ("Soporte_Compacto_6061", "Tapa_Brida_Compacta", "Reten_Guia_PosY", "Reten_Guia_NegY")),
    ("GR-04", "Interfaz de accionamiento y topes",
     ("Acople_M12_M8_Compacto", "Tuerca_Apoyo_Cono_M8", "Tope_Apertura_6mm")),
)
for code, title, names in groups:
    positions = (53, 117, 181, 246) if len(names) == 4 else (62, 148, 231)
    views = []
    for index, (name, x) in enumerate(zip(names, positions), 1):
        file = GRP / (name + ".ipt")
        short = name.replace("_Compacto", "").replace("_1L51090", "").replace("_Refuerzo", "")
        scale = .28
        views += [
            view(f"{code}-{index} planta", file, x, 156, scale, "top", ("x",), label=short.replace("_", " ")),
            view(f"{code}-{index} alzado", file, x, 94, scale, "front", ("y",)),
        ]
    gripper_sheets.append(sheet(code, title, views, ("Medidas en mm. Pendiente acotado de roscas y tolerancias de fabricación.",)))

selection = {"Columna": ("SCARA / Columna", columns, "Columna R01 de Ø203. Guía 3"),
             "Brazos": ("SCARA / Brazo", [arm_sheet], "Eslabones de estudio BR-01 y BR-02"),
             "Gripper": ("SCARA / Gripper", gripper_sheets, "Etapa 7. Gripper 1L51090 reforzado")}
only = globals().get("ONLY_BOOK")
errors = []
for name, args in selection.items():
    if (only is None or name == only) and not (OUTPUT / (name + ".idw")).exists():
        try:
            print_book(name, *args)
        except Exception as error:
            errors.append(f"{name}: {error}")
if errors:
    raise RuntimeError("\n".join(errors))


def circle_at(x, diameter, point=False):
    selector = {"center_model_mm": [x, 0, 0], "diameter_model_mm": diameter}
    if point:
        selector["point"] = "center"
    return selector


def functional(id_, kind, position, *geometry):
    return {"id": id_, "kind": kind, "position_mm": position, "geometry": list(geometry)}


arm_geometry = ((475, 62, 47, 48, 126), (275, 20, 72, 207, 249))
for index, (length, left, right, left_text, right_text) in enumerate(arm_geometry):
    plant = arms[index * 2]
    plant["functional_dimensions"] = [
        functional("entre_ejes", "horizontal", [plant["position_mm"][0], 181],
                   circle_at(0, left, True), circle_at(length, right, True)),
        functional("alojamiento_1", "diameter", [left_text, 165], circle_at(0, left)),
        functional("alojamiento_2", "diameter", [right_text, 165], circle_at(length, right)),
    ]
gripper_sheets[0]["views"][0]["label_position_mm"] = [26, 61]
gripper_sheets[0]["views"][0]["scale"] = .25
gripper_sheets[0]["views"][1]["scale"] = .25
gripper_sheets[0]["views"][2]["scale"] = .5
for index, radius, pos in ((1, 130, 145), (2, 120, 240)):
    plant = columns[1]["views"][index]
    plant["functional_dimensions"] = [
        functional("paso_central", "diameter", [pos-7, 139], circle_at(0, 183)),
        functional("taladro", "diameter", [pos+22, 141], circle_at(radius, 11)),
        functional("centros_opuestos", "horizontal", [pos, 167],
                   circle_at(-radius, 11, True), circle_at(radius, 11, True)),
    ]

extra = {
    "Columna_R02": ("SCARA / Columna", columns, "Columna R01 de Ø203. Guía 3", "R02"),
    "Brazos_R02": ("SCARA / Brazo", [arm_sheet], "Eslabones BR-01 y BR-02", "R02"),
    "Gripper_R02": ("SCARA / Gripper", gripper_sheets, "Etapa 7. Gripper 1L51090 reforzado", "R02"),
}
montage = HERE / "Montaje_R01"
if (montage / "SCARA_R01_Montaje_documental.iam").exists():
    montage_views = [
        sheet("SC-00", "SCARA extendido y eje Z", [
            view("Alzado", montage / "SCARA_R01_Montaje_documental.iam", 76, 127, .115),
            view("Isométrica", montage / "SCARA_R01_Montaje_documental.iam", 219, 126, .115, "iso"),
        ], ("Montaje documental de columna, eslabones y gripper 1L51090.",
            "A1/A2 y THK BNS 2525 nominales. Interfaces de transmisión y montaje bajo estudio.")),
        sheet("SC-01", "Pernos A1 y A2 y eje Z nominal", [
            view("A1 Eje", montage / "A1_Eje_Estudio.ipt", 53, 124, .5, axes=("x", "y")),
            view("A2 Perno", montage / "A2_Perno_Estudio.ipt", 142, 123, .75, axes=("x", "y")),
            view("Z-00 Alojamiento y eje", montage / "Z-00_BNS2525_Referencia.iam", 231, 120, .22, axes=("x", "y")),
        ], ("Asientos nominales: A1 Ø35, A2 Ø20. Radios y ajustes pendientes.",
            "BNS 2525 es referencia comercial de cálculo. Ranuras y tuercas simplificadas.")),
    ]
    extra["Montaje"] = ("SCARA / Montaje", montage_views, "Montaje documental R01", "R01")

accel = ROOT / "Caja_Planetaria/Design Accelerator"
reference_gears = []
for x, name in zip((51, 115, 181, 247), ("Engranaje recto11", "Engranaje recto12", "Engranaje recto22", "Engranaje recto23")):
    reference_gears.append(view(name, accel / (name + ".ipt"), x, 126, .24, "top", ("x",)))
extra["Planetario_Referencia"] = (
    "SCARA / Planetario",
    [
        sheet("PL-00", "Reductor y componentes de referencia", [
            view("Porta planetarios", ROOT / "Porta_Planetarios.ipt", 72, 123, .38, "top", ("x",)),
            view("Caja reductora", ROOT / "Caja_Reductora.ipt", 197, 122, .36, "front", ("y",)),
        ], ("Geometría de origen. Quedan por definir ancho, perfil y brida para D2.",)),
        sheet("PL-01", "Ruedas dentadas del modelo de origen", reference_gears,
              ("Nombres de archivos del Design Accelerator. Dentado anterior a la corrección propuesta.",)),
    ],
    "Inventor. Referencia anterior a la corrección de perfil",
    "REF",
)

planetario = HERE / "Planetario_R02"
if (planetario / "PG-00_Planetario_R02.iam").is_file():
    def pg(file):
        return planetario / file

    extra["Planetario_R02"] = (
        "SCARA / Planetario",
        [
            sheet("PG-00", "Conjunto planetario 6:1", [
                view("Planta", pg("PG-00_Planetario_R02.iam"), 74, 118, .52, "top"),
                view("Isométrica", pg("PG-00_Planetario_R02.iam"), 218, 118, .51, "iso"),
            ], ("Módulo 2 mm; entrecentro 39 mm; 3 planetas a 120°; dentado recto.",
                "1 solar, 1 corona, 3 planetas, 1 porta, 3 pernos, 3 NA6902-XL y apoyo solar 6206.")),
            sheet("PG-01", "Solar con eje integral", [
                view("Planta", pg("PG-03_Solar_Eje_R02.ipt"), 54, 126, 1.1, "top"),
                view("Alzado", pg("PG-03_Solar_Eje_R02.ipt"), 139, 123, .9, "front", ("y",)),
                view("Isométrica", pg("PG-03_Solar_Eje_R02.ipt"), 231, 122, .83, "iso"),
            ], ("13 dientes, ancho 40 mm, x = +0,25. Material previsto: SAE 4340.",
                "Asiento nominal Ø30 para 6206. Ajuste, ranurado del acople y radios pendientes.")),
            sheet("PG-02", "Planeta y asiento del rodamiento", [
                view("Planta", pg("PG-04_Planeta_R02.ipt"), 61, 123, 1., "top",
                     functional_dimensions=[functional("Paso rodamiento", "diameter", [62, 162], circle_at(0, 28))]),
                view("Alzado", pg("PG-04_Planeta_R02.ipt"), 150, 124, .9, "front", ("y",)),
                view("Isométrica", pg("PG-04_Planeta_R02.ipt"), 232, 123, .75, "iso"),
            ], ("26 dientes, ancho 40 mm, x = -0,25. Cantidad 3. Material previsto: SAE 4340.",
                "Alojamiento nominal Ø28 para INA NA6902-XL (15 × 28 × 23 mm). Retención por definir.")),
            sheet("PG-03", "Corona interna", [
                view("Planta", pg("PG-05_Corona_R02.ipt"), 70, 122, .59, "top", ("x",)),
                view("Alzado", pg("PG-05_Corona_R02.ipt"), 219, 121, .5, "front", ("y",)),
            ], ("65 dientes internos, ancho 40 mm, x = -0,25. Material previsto: SAE 4340.",
                "Dentado generado en Inventor. Fijación de la corona a la carcasa pendiente.")),
            sheet("PG-04", "Porta planetas y perno", [
                view("Porta planetas", pg("PG-06_Porta_Planetas_R02.ipt"), 71, 121, .68, "front", ("x",)),
                view("Perno de planeta", pg("PG-07_Perno_Planeta_R02.ipt"), 196, 121, 1.05, "front", ("y",)),
            ], ("Porta derivado del componente de origen. 3 pernos lisos Ø15 nominales.",
                "Perno en SAE 4140 LC a flexión. Ajuste en el porta y retención axial por definir.")),
            sheet("PG-05", "Caja centradora sobre junta D2", [
                view("Planta", pg("PG-08_Caja_Centradora_R02.ipt"), 68, 122, .34, "top", ("x",)),
                view("Alzado", pg("PG-08_Caja_Centradora_R02.ipt"), 207, 124, .32, "front", ("y",)),
            ], ("Brida de referencia de D2 Ø270 con 6 pasos Ø11 en Ø240. Cuerpo Ø181 × 100.",
                "Envolvente centradora de estudio. Definir tapa, fijación de corona y ajustes de montaje.")),
        ],
        "Pares nativos de Design Accelerator y montaje PG-00",
        "R02",
    )
    extra["Articulaciones_y_Montaje_R02"] = (
        "SCARA / Articulaciones",
        [
            sheet("SC-00", "Conjunto extendido con planetario", [
                view("Alzado", montage / "SCARA_R02_Montaje_Con_Planetario.iam", 76, 129, .108),
                view("Isométrica", montage / "SCARA_R02_Montaje_Con_Planetario.iam", 218, 129, .108, "iso"),
            ], ("Montaje de estudio con columna Ø203, planetario R02, brazos BR-01/02, BNS 2525 y gripper actual.",
                "La correa Poly Chain y sus poleas figuran como envolventes de estudio.")),
            sheet("SC-01", "Árboles A1 y A2", [
                view("A1 nominal", montage / "A1_Eje_Estudio.ipt", 53, 124, .59, axes=("x", "y")),
                view("A2 nominal", montage / "A2_Perno_Estudio.ipt", 143, 124, .73, axes=("x", "y")),
                view("A2 Ø35 propuesto", montage / "A2-02_Eje35_Estudio.ipt", 233, 124, .56, axes=("x", "y")),
            ], ("Acero de cálculo SAE 4140 LC. A1 asiento Ø35. A2 actual Ø20; propuesta nominal Ø35.",
                "La propuesta A2 es un sólido liso de estudio; hombros, radios, chaveta y apoyos por definir.")),
            sheet("SC-02", "Rodamientos de articulación", [
                view("FAG 32007X", pg("FAG_32007X_Envolvente.ipt"), 58, 123, .83, "top", ("x",)),
                view("FAG 7204B", pg("FAG_7204B_Envolvente.ipt"), 143, 123, .91, "top", ("x",)),
                view("SKF 7307 BECBP", pg("SKF_7307_BECBP_Envolvente.ipt"), 229, 123, .77, "top", ("x",)),
            ], ("Envolventes de catálogo de los rodamientos. El 7204B se conserva como referencia de la guía.",
                "El 7307 BECBP es candidato para A2. Falta dimensionar su alojamiento y precarga.")),
            sheet("SC-03", "Eje Z y conjunto de tuercas", [
                view("Alzado BNS 2525", montage / "Z-00_BNS2525_Referencia.iam", 76, 124, .29, "front", ("y",)),
                view("Isométrica", montage / "Z-00_BNS2525_Referencia.iam", 221, 124, .29, "iso"),
            ], ("Referencia comercial THK BNS 2525. Ranuras y tuercas simplificadas.",
                "Se conserva la configuración existente para el cálculo y el montaje.")),
        ],
        "Geometría nativa y envolventes de catálogo",
        "R02",
    )
    extra["Transmision_A2_R02"] = (
        "SCARA / Transmisión A2",
        [
            sheet("SC-04", "Estudio de poleas y espacio de montaje", [
                view("Planta del montaje", montage / "A2-00_Estudio_PolyChain_640.iam", 79, 126, .105, "top"),
                view("Envolventes y recorrido", montage / "A2-01_Envolventes_PolyChain_640.ipt", 217, 126, .37, "top"),
            ], ("Gates Poly Chain GT Carbon 8MGT-640-36. Poleas de 25 y 50 dientes; entrecentro 166,96 mm.",
                "Envolventes de estudio. Faltan el dentado CAD, la posición axial definitiva y el tensor.")),
        ],
        "Vista del estudio de montaje y trayectoria primitiva",
        "R02",
    )

for name, args in extra.items():
    if (only is None or only == name) and not (OUTPUT / (name + ".idw")).exists():
        try:
            print_book(name, *args)
        except Exception as error:
            import traceback
            traceback.print_exc()
            errors.append(f"{name}: {error}")
if errors:
    raise RuntimeError("\n".join(errors))
