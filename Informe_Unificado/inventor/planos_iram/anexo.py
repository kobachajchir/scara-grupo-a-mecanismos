"""Carpeta de planos: copia los PDF a Informe_Unificado/planos, une la carpeta en un PDF y escribe
el Anexo F del informe (índice de planos + planos insertados). Se corre con Python común (sin Inventor)."""
import json, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from catalogo import PIEZAS

H = Path(__file__).resolve().parents[1]
RAIZ = H.parent
SRC_P, SRC_C = H / "Planos_IRAM" / "piezas", H / "Planos_IRAM" / "conjuntos"
DEST = RAIZ / "planos"
DEST.mkdir(exist_ok=True)

log_p = json.loads((SRC_P / "_log.json").read_text(encoding="utf-8"))
log_c = json.loads((SRC_C / "_log.json").read_text(encoding="utf-8"))

CONJ = [("SC-00", "Robot SCARA RRPR - conjunto general", "Conjunto"),
        ("CL-00", "Columna soldada", "Subconjunto"),
        ("PG-20", "Reductor planetario 6:1 completo", "Subconjunto"),
        ("BR-00", "Brazo (eslabones, ejes y correa)", "Subconjunto"),
        ("Z-10", "Eje Z con gripper", "Subconjunto"),
        ("GR-00", "Gripper neumático 1L51090", "Subconjunto")]
GRUPO = {"CL": "CL-00", "PG": "PG-20", "BR": "BR-00", "BM": "BR-00", "GR": "GR-00"}

lista = []
for cod, nom, tipo in CONJ:
    if (SRC_C / f"{cod}.pdf").exists():
        lista.append((cod, nom, tipo, "A3", log_c.get(cod, {}).get("escala", "-"), "-", SRC_C / f"{cod}.pdf"))
for cod, nom, mod, mat, _ in PIEZAS:
    if (SRC_P / f"{cod}.pdf").exists():
        lista.append((cod, nom, "Pieza", "A4", log_p.get(cod, {}).get("escala", "-"), GRUPO[cod[:2]], SRC_P / f"{cod}.pdf"))

# Ordenar: conjunto general, y cada subconjunto seguido de sus piezas.
orden = []
orden.append(lista[0])
for cod, *_ in CONJ[1:]:
    orden += [x for x in lista if x[0] == cod]
    orden += [x for x in lista if x[2] == "Pieza" and x[5] == cod]
assert len(orden) == len(lista), (len(orden), len(lista))

for i, x in enumerate(orden, 1):
    shutil.copy2(x[6], DEST / f"{i:02d}_{x[0]}.pdf")

# Índice en texto para la carpeta.
idx = ["N.º | Código | Denominación | Tipo | Formato | Escala | Pertenece a"]
idx += [f"{i:02d} | {x[0]} | {x[1]} | {x[2]} | {x[3]} | {x[4]} | {x[5]}" for i, x in enumerate(orden, 1)]
(DEST / "00_Indice_de_planos.txt").write_text("\n".join(idx) + "\n", encoding="utf-8")


def esc(t):
    return str(t).replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")


tex = [r"La carpeta reúne los planos del robot según las normas IRAM de dibujo técnico: formatos IRAM 4504 "
       r"(A4 vertical para piezas y A3 horizontal para conjuntos, con margen de archivo de 25~mm), rótulo y lista de "
       r"piezas IRAM 4508, escalas IRAM 4505, líneas IRAM 4502, vistas por el método ISO~E (primer diedro, IRAM 4501) "
       r"y acotación IRAM 4513, en milímetros. Cada pieza fabricada tiene su plano con tres vistas, perspectiva isométrica, "
       r"ejes y cotas; las ruedas dentadas llevan vista frontal, corte A-A y vista lateral, con los datos del dentado. Los subconjuntos y el conjunto general muestran el montaje en tres vistas (corte o alzado, vista lateral y planta) y perspectiva, con globos de posición y la lista de piezas. "
       r"Los elementos comerciales (rodamientos, tornillería, cilindro neumático, resorte, husillo BNS y correa) no llevan "
       r"plano propio: se designan por norma o catálogo en la lista de piezas del subconjunto.",
       "",
       r"\subsection*{Índice de planos}",
       r"{\small\begin{longtable}{rllllll}\toprule N.º&Plano&Denominación&Tipo&Formato&Escala&Pág.\\\midrule\endhead"]
for i, x in enumerate(orden, 1):
    tex.append(f"{i}&{x[0]}&{esc(x[1])}&{x[2]}&{x[3]}&{x[4]}&\\pageref{{plano:{x[0]}}}\\\\")
tex.append(r"\bottomrule\end{longtable}}")
tex.append(r"\clearpage")
for i, x in enumerate(orden, 1):
    rel = f"../../planos/{i:02d}_{x[0]}.pdf"
    opts = "pages=-,fitpaper=true" if x[3] == "A3" else "pages=-"
    tex.append(f"\\includepdf[{opts},pagecommand={{\\thispagestyle{{empty}}}},"
               f"addtotoc={{1,subsection,2,{{Plano {x[0]}: {esc(x[1])}}},plano:{x[0]}}}]{{{rel}}}")
(RAIZ / "tex" / "anexo_planos.tex.in").write_text("\n".join(tex) + "\n", encoding="utf-8")

# PDF único de la carpeta (para imprimir).
try:
    from pypdf import PdfWriter
    w = PdfWriter()
    for i, x in enumerate(orden, 1):
        w.append(str(DEST / f"{i:02d}_{x[0]}.pdf"))
    w.write(str(DEST / "Carpeta_de_planos_SCARA_GrupoA.pdf"))
except ImportError:
    print("pypdf no disponible: sin PDF único")
print(len(orden), "planos")
