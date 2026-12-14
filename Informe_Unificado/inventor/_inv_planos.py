"""Inventario de componentes de los conjuntos para la carpeta de planos IRAM."""
from pathlib import Path
import json

H = Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor")
tops = [H / "Montaje_R01/SCARA_R02_Montaje_Con_Planetario.iam",
        H / "Diseno_R03/Z-10_Subconjunto_EjeZ_Gripper_R03.iam",
        H / "Columna_R01/CL-00_Columna_GrupoA.iam",
        H / "Planetario_R02/PG-00_Planetario_R02.iam"]
print("abiertos:", [app.Documents.Item(i).FullFileName for i in range(1, app.Documents.Count + 1)][:20])
res = {}
prior = app.SilentOperation
app.SilentOperation = True
try:
    for t in tops:
        doc = app.Documents.Open(str(t), False)
        def walk(occs, depth, out):
            for i in range(1, occs.Count + 1):
                o = occs.Item(i)
                try:
                    f = o.Definition.Document.FullFileName
                except Exception:
                    f = "?"
                out.append(("  " * depth) + f"{o.Name} | {Path(f).name} | vis={o.Visible} sup={o.Suppressed}")
                if o.DefinitionDocumentType == 12291 and depth < 2 and not o.Suppressed:
                    walk(o.SubOccurrences, depth + 1, out)
        out = []
        walk(doc.ComponentDefinition.Occurrences, 0, out)
        res[t.name] = out
finally:
    app.SilentOperation = prior
(H / "_inv_planos.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
for k, v in res.items():
    print("==", k, len(v))
    for line in v:
        print(line)
