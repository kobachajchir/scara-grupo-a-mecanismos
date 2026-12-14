"""Arma los conjuntos R03 para documentar (sin tocar los originales) y genera sus planos IRAM A3."""
import sys, json, traceback
from pathlib import Path
sys.path.insert(0, str(Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\planos_iram")))
import ensamble, pieza
from catalogo import PIEZAS, COMERCIALES, H, G, R03, MO, PG, CL

OUT = H / "Planos_IRAM" / "conjuntos"
MOD = H / "Planos_IRAM" / "modelos"
OUT.mkdir(parents=True, exist_ok=True)
MOD.mkdir(parents=True, exist_ok=True)
TPL = r"C:\Users\Public\Documents\Autodesk\Inventor 2027\Templates\es-ES\Metric\ISO.idw"
TPL_IAM = r"C:\Users\Public\Documents\Autodesk\Inventor 2027\Templates\es-ES\Metric\Standard (mm).iam"
FECHA = "13/12/2026"
SCARA = MO / "SCARA_R02_Montaje_Con_Planetario.iam"
import os
sel = [x for x in os.environ.get("SEL", "").split(",") if x] or globals().get("SEL")
REHACER = globals().get("REHACER_MODELOS", False)

app.SilentOperation = True
app.Documents.CloseAll()
for d in list(app.Documents):
    if d.DocumentType == 12292:
        d.Close(True)


def tpl_iam():
    p = Path(TPL_IAM)
    if p.exists():
        return str(p)
    return app.FileManager.GetTemplateFile(12291, 8962)


def nuevo_conjunto(nombre, piezas):
    """piezas: [(archivo, matriz)] -> crea y guarda un .iam con las ocurrencias fijas."""
    destino = MOD / nombre
    if destino.exists() and not REHACER:
        return destino
    for d_ in list(app.Documents):
        if Path(d_.FullFileName) == destino:
            d_.Close(True)
    doc = app.Documents.Add(12291, tpl_iam(), False)
    occs = doc.ComponentDefinition.Occurrences
    for archivo, matriz in piezas:
        o = occs.Add(str(archivo), matriz)
        o.Grounded = True
    doc.SaveAs(str(destino), False)
    doc.Close(True)
    return destino


# ------------------------------------------------------------------ modelos R03 para documentar
sc = app.Documents.Open(str(SCARA), False)
top = {sc.ComponentDefinition.Occurrences.Item(i).Name: sc.ComponentDefinition.Occurrences.Item(i)
       for i in range(1, sc.ComponentDefinition.Occurrences.Count + 1)}
nombres = list(top)
print("SCARA:", nombres, flush=True)


def occ_por_archivo(fragmento):
    for o in top.values():
        if fragmento in Path(o.Definition.Document.FullFileName).name:
            return o
    raise KeyError(fragmento)


def mat(o):
    m = app.TransientGeometry.CreateMatrix()
    m.SetToIdentity()
    m.TransformBy(o.Transformation)
    return m


pg00, pg08 = occ_por_archivo("PG-00_Planetario"), occ_por_archivo("PG-08_Caja")
reductor = nuevo_conjunto("PG-20_Reductor_completo_R03.iam",
                          [(PG / "PG-00_Planetario_R02.iam", mat(pg00)), (PG / "PG-08_Caja_Centradora_R02.ipt", mat(pg08))])

br00 = occ_por_archivo("BR-00_Brazo")
hijos = {Path(br00.SubOccurrences.Item(i).Definition.Document.FullFileName).name: br00.SubOccurrences.Item(i)
         for i in range(1, br00.SubOccurrences.Count + 1)}
piezas_brazo = [(R03 / "BR-01_Eslabon1_R03.ipt", mat(hijos["BR-01_Eslabon1.ipt"])),
                (R03 / "BR-02_Eslabon2_R03.ipt", mat(hijos["BR-02_Eslabon2.ipt"])),
                (MO / "A1_Eje_Estudio.ipt", mat(occ_por_archivo("A1_Eje_Estudio"))),
                (MO / "A2_Perno_Estudio.ipt", mat(occ_por_archivo("A2_Perno_Estudio"))),
                (MO / "A2-01_Envolventes_PolyChain_640.ipt", mat(occ_por_archivo("A2-01_Envolventes")))]
brazo = nuevo_conjunto("BR-00_Brazo_R03.iam", piezas_brazo)

# Gripper: modelo documental del informe (Figuras_R01), en posición cerrada. No se usa el ensamble experimental.
GRIP_DOC = H / "Figuras_R01" / "Gripper_Documental_1L51090.iam"
gripper = MOD / "GR-00_Gripper_1L51090.iam"
if not gripper.exists() or REHACER:
    gd_ = app.Documents.Open(str(GRIP_DOC), False)
    gd_.SaveAs(str(gripper), True)
    gd_.Close(True)
    gdoc = app.Documents.Open(str(gripper), True)
    try:
        gdoc.ComponentDefinition.Parameters.Item("Carrera_Apertura").Expression = "0 mm"
        il = app.ApplicationAddIns.ItemById("{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}").Automation
        il.RunRule(gdoc, "Movimiento_Compacto")
        gdoc.Update2(False)
    except Exception as e:
        print("gripper cerrado:", e)
    gdoc.Save2(True)
    gdoc.Close(True)

# Eje Z + gripper: mismas posiciones que el subconjunto Z-10 R03, con el gripper documental.
z10 = app.Documents.Open(str(R03 / "Z-10_Subconjunto_EjeZ_Gripper_R03.iam"), False)
zocc = {Path(z10.ComponentDefinition.Occurrences.Item(i).Definition.Document.FullFileName).name: z10.ComponentDefinition.Occurrences.Item(i)
        for i in range(1, z10.ComponentDefinition.Occurrences.Count + 1)}
ejez = nuevo_conjunto("Z-10_EjeZ_Gripper_R03.iam", [
    (MO / "Z-00_BNS2525_Referencia.iam", mat(zocc["Z-00_BNS2525_Referencia.iam"])),
    (gripper, mat(zocc["Gripper_1_millon_Refuerzo_Experimental.iam"]))])

ident = app.TransientGeometry.CreateMatrix()
robot = nuevo_conjunto("SC-00_Robot_SCARA_R03.iam", [
    (CL / "CL-00_Columna_GrupoA.iam", mat(occ_por_archivo("CL-00_Columna"))),
    (reductor, ident), (brazo, ident),
    (MO / "Z-00_BNS2525_Referencia.iam", mat(occ_por_archivo("Z-00_BNS2525"))),
    (gripper, mat(occ_por_archivo("Gripper_1_millon")))])

# ------------------------------------------------------------------ especificaciones de planos
POR_ARCHIVO = {Path(m).name: (c, n, mt) for c, n, m, mt, _ in PIEZAS}
SUB = {"CL-00_Columna_GrupoA.iam": ("CL-00", "Columna soldada", "Según CL-00"),
       "PG-20_Reductor_completo_R03.iam": ("PG-20", "Reductor planetario 6:1 completo", "Según PG-20"),
       "PG-00_Planetario_R02.iam": ("PG-00", "Tren planetario", "Según PG-20"),
       "BR-00_Brazo_R03.iam": ("BR-00", "Brazo (eslabones, ejes y correa)", "Según BR-00"),
       "GR-00_Gripper_1L51090.iam": ("GR-00", "Gripper neumático 1L51090", "Según GR-00"),
       "Z-10_EjeZ_Gripper_R03.iam": ("Z-10", "Eje Z con gripper", "Según Z-10")}


def filas_items(asm_path, tope):
    doc = app.Documents.Open(str(asm_path), False)
    grupos = {}

    def walk(occs, nivel):
        for i in range(1, occs.Count + 1):
            o = occs.Item(i)
            if o.Suppressed or not o.Visible:
                continue
            f = Path(o.Definition.Document.FullFileName).name
            expandir = o.DefinitionDocumentType == 12291 and f not in COMERCIALES and (nivel < tope or f not in SUB)
            if expandir:
                walk(o.SubOccurrences, nivel + 1)
            else:
                grupos.setdefault(f, []).append(o)

    walk(doc.ComponentDefinition.Occurrences, 0)

    def clave(f):
        if f in SUB:
            return (0, SUB[f][0])
        if f in POR_ARCHIVO:
            return (1, POR_ARCHIVO[f][0])
        return (2, COMERCIALES.get(f, (f,))[0])

    filas, occ_items, sin = [], {}, []
    for pos, f in enumerate(sorted(grupos, key=clave), 1):
        n = len(grupos[f])
        if f in SUB:
            c, nom, mt = SUB[f]
            filas.append((pos, n, nom, c, mt))
        elif f in POR_ARCHIVO:
            c, nom, mt = POR_ARCHIVO[f]
            filas.append((pos, n, nom, c, mt))
        elif f in COMERCIALES:
            nom, norma, mt = COMERCIALES[f]
            filas.append((pos, n, nom, norma, mt))
        else:
            filas.append((pos, n, Path(f).stem, "-", "-"))
            sin.append(f)
        occ_items[pos] = grupos[f]
    return doc, filas, occ_items, sin


CONJUNTOS = [
    ("CL-00", "Columna soldada", CL / "CL-00_Columna_GrupoA.iam", 2, dict(corte=True,
        notas=["Cordón en filete en todo el contorno del tubo, en ambas bridas; electrodo E7018-1. Dimensionado en la Etapa 2."])),
    ("PG-20", "Reductor planetario 6:1 completo", reductor, 2, dict(corte=True,
        notas=["Relación 6:1 (corona fija, entrada por el solar, salida por el porta). m = 2; z = 13 / 26 / 65; b = 90.",
               "La corona (h7/H7) queda apretada entre la carcasa PG-08 y la tapa PG-10 con 6 x M8 clase 8.8 (par por rozamiento)."])),
    ("BR-00", "Brazo (eslabones, ejes y correa)", brazo, 2, dict(corte=False,
        notas=["Distancia entre ejes: A1-A2 = 475; A2-Z = 275. Correa Gates Poly Chain GT Carbon 8MGT-640-36, poleas de 25/50 dientes."])),
    ("GR-00", "Gripper neumático 1L51090", gripper, 2, dict(corte=True,
        notas=["Cierre por resorte Bordignon 1L51090 (falla segura); apertura con cilindro FESTO AEVUZ-50-25. Presión de apertura en la Etapa 7."])),
    ("Z-10", "Eje Z con gripper", ejez, 0, dict(corte=False,
        notas=["Eje Z: husillo de bolas con estriado THK BNS 2525 (envolvente de catálogo)."])),
    ("SC-00", "Robot SCARA RRPR - conjunto general", robot, 0, dict(corte=False,
        notas=["Alcance radial 200 a 750 mm (L1 = 475, L2 = 275). Articulaciones A1 y A2 de rotación y eje Z prismático.",
               "Ver subconjuntos CL-00, PG-20, BR-00, GR-00 y Z-10, y los planos de pieza del Anexo F."])),
]

log = json.loads((OUT / "_log.json").read_text(encoding="utf-8")) if (OUT / "_log.json").exists() else {}
for cod, nom, modelo, tope, extra in CONJUNTOS:
    if sel and cod not in sel:
        continue
    try:
        doc, filas, occ_items, sin = filas_items(modelo, tope)
        spec = dict(codigo=cod, titulo=nom, modelo=modelo, plantilla=TPL, filas=filas, items_occ=occ_items, **extra)
        dr, info = ensamble.plano_conjunto(app, spec, FECHA, salida=OUT / f"{cod}.idw")
        pieza.exportar_pdf(app, dr, OUT / f"{cod}.pdf")
        dr.Close(True)
        info["filas"] = filas
        info["sin_catalogo"] = sin
        log[cod] = info
        (OUT / "_log.json").write_text(json.dumps(log, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
        print(cod, info["escala"], "globos", info["globos"], "filas", len(filas), "sin", sin, "superpos", info.get("superpos"), flush=True)
    except Exception as e:
        traceback.print_exc()
        log[cod] = {"error": str(e)}
        for d in list(app.Documents):
            if d.DocumentType == 12292:
                d.Close(True)
(OUT / "_log.json").write_text(json.dumps(log, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
app.SilentOperation = False
