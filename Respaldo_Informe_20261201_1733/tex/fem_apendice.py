"""Genera el apartado de los dos estudios de tensión de Inventor."""
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "inventor/FEM_Inventor"
STUDIES = {
    "Cordon": (
        "Cordón tubo--brida inferior",
        r"Columna soldada con cateto nominal de 6 mm y un alivio de 0,2 mm bajo el tubo para transmitir la carga por el cordón. Cara inferior de D1 fija. Fuerza y momento de la Etapa 1 aplicados en el anillo de D2.",
    ),
    "Brida_D1": (
        "Brida D1 y agujeros",
        r"Brida de 25 mm con seis agujeros de $\varnothing11\mm$ en un círculo de $\varnothing260\mm$. Apoyo inferior equivalente. Las acciones en los agujeros se obtienen de la tabla de pernos de la Etapa 3.",
    ),
}


def decimal(value, precision):
    return f"{value:.{precision}f}".replace(".", ",")


def latex():
    lines = ["Se definieron dos modelos nativos para el entorno Análisis de tensión de Autodesk Inventor."]
    for key, (label, notes) in STUDIES.items():
        lines.append(r"\paragraph{" + label + ".} " + notes)
        record_path = RESULTS / f"{key}.json"
        if not record_path.exists():
            lines.append("Pendiente de resolución y captura en Inventor.")
            continue
        record = json.loads(record_path.read_text(encoding="utf-8"))
        lines.append(record["description_tex"])
        for suffix, caption in (
            ("Von_Mises", "Tensión equivalente de von Mises (MPa)"),
            ("Desplazamiento", "Desplazamiento total (mm)"),
        ):
            if (RESULTS / f"{key}_{suffix}.png").is_file():
                image = f"../../inventor/FEM_Inventor/{key}_{suffix}.png"
                lines.append(r"\begin{figure}[H]\centering\includegraphics[width=.92\linewidth]{" +
                             image + r"}\caption{" + label + ". " + caption + r".}\end{figure}")
    return "\n".join(lines)
