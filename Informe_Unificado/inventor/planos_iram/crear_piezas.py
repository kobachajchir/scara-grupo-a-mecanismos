"""Genera un plano IRAM A4 por pieza fabricada (idw + pdf) en inventor/Planos_IRAM/piezas."""
import sys, json, traceback
from pathlib import Path
sys.path.insert(0, str(Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\planos_iram")))
import pieza
from catalogo import PIEZAS, H

OUT = H / "Planos_IRAM" / "piezas"
OUT.mkdir(parents=True, exist_ok=True)
TPL = r"C:\Users\Public\Documents\Autodesk\Inventor 2027\Templates\es-ES\Metric\ISO.idw"
FECHA = "13/12/2026"
import os
sel = [x for x in os.environ.get("SEL", "").split(",") if x] or globals().get("SEL")
for d in list(app.Documents):
    if d.DocumentType == 12292:
        d.Close(True)
log = json.loads((OUT / "_log.json").read_text(encoding="utf-8")) if (OUT / "_log.json").exists() else {}
for cod, nom, mod, mat, extra in PIEZAS:
    if sel and cod not in sel:
        continue
    try:
        m = app.Documents.Open(str(mod), False)
        masa = m.ComponentDefinition.MassProperties.Mass
        spec = dict(codigo=cod, titulo=nom, modelo=mod, material=mat, plantilla=TPL,
                    masa=f"{masa:.3f} kg".replace(".", ","), **extra)
        dr, info = pieza.plano_pieza(app, spec, FECHA, salida=OUT / f"{cod}.idw")
        pieza.exportar_pdf(app, dr, OUT / f"{cod}.pdf")
        dr.Close(True)
        log[cod] = info
        (OUT / "_log.json").write_text(json.dumps(log, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
        print(cod, info["escala"], {k: (v["diam"], v["radio"], v["ord_h"], v["ord_v"], len(v["err"])) for k, v in info["cotas"].items()}, "superpos (mov, borr, quedan):", info.get("superpos"), flush=True)
    except Exception as e:
        traceback.print_exc()
        log[cod] = {"error": str(e)}
        print(cod, "ERROR", e, flush=True)
        for d in list(app.Documents):
            if d.DocumentType == 12292:
                d.Close(True)
(OUT / "_log.json").write_text(json.dumps(log, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
