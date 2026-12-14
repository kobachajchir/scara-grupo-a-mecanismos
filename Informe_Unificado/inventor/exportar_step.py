"""Exporta la geometría CAD de origen de cada estudio FEM."""
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "FEM" / "STEP"
OUT.mkdir(parents=True, exist_ok=True)
GRIPPER = ROOT / "Gripper" / "Gripper_1M" / "Modelo_3D"
sources = {
    "Columna": HERE / "Columna_R01" / "CL-00_Columna_GrupoA.iam",
    "Brida_D1": HERE / "Columna_R01" / "CL-02_Brida_D1.ipt",
    "Eslabon1": HERE / "Brazo_R01" / "BR-01_Eslabon1.ipt",
    "Eslabon2": HERE / "Brazo_R01" / "BR-02_Eslabon2.ipt",
    "Mordaza": GRIPPER / "Mordaza_1L51090_Refuerzo.ipt",
    "Lengueta": GRIPPER / "Lengueta_Acero.ipt",
    "Arandela": GRIPPER / "Arandela_1L51090_Refuerzo.ipt",
    "Tirante": GRIPPER / "Tirante_1L51090.ipt",
}
for label, basename in (("Eje_A1", "A1_Eje_Estudio"), ("Perno_A2", "A2_Perno_Estudio")):
    shaft = HERE / "Montaje_R01" / (basename + ".ipt")
    if shaft.exists():
        sources[label] = shaft

translator = app.ApplicationAddIns.ItemById("{90AF7F40-0C01-11D5-8E83-0010B541CD80}")
ctx = app.TransientObjects.CreateTranslationContext()
ctx.Type = 13059
index = OUT / "procedencia.json"
records = json.loads(index.read_text(encoding="utf-8")) if index.exists() else {}
old = app.SilentOperation
app.SilentOperation = True
try:
    for label, source in sources.items():
        fingerprint = hashlib.sha256(source.read_bytes()).hexdigest()
        target = OUT / (label + ".step")
        if target.exists() and records.get(label, {}).get("sha256") == fingerprint:
            continue
        document = app.Documents.Open(str(source), False)
        options = app.TransientObjects.CreateNameValueMap()
        translator.HasSaveCopyAsOptions(document, ctx, options)
        medium = app.TransientObjects.CreateDataMedium()
        temporary = target.with_suffix(".actualizando.step")
        medium.FileName = str(temporary)
        translator.SaveCopyAs(document, ctx, options, medium)
        temporary.replace(target)
        records[label] = {
            "inventor": str(source),
            "sha256": fingerprint,
            "step": target.name,
            "volumen_mm3": document.ComponentDefinition.MassProperties.Volume * 1000,
        }
        print(f"{label}: {target}", flush=True)
finally:
    index.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
    app.SilentOperation = old
