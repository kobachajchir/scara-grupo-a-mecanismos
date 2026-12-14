import json, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from slides import S

ROOT = "C:/Users/kobac/OneDrive/Escritorio/Facultad/Mecanismos y elementos de maquinas/Trabajo Practico Integrador-20261110T200320Z-1-001/Trabajo Practico Integrador/"
FIG = ROOT + "Presentacion_Final/figuras/"
plt.rcParams.update({"mathtext.fontset": "dejavusans", "font.family": "Segoe UI"})

# imágenes reales (renders) recortadas al contenido
def crop_alpha(src, dst, bg=None):
    im = Image.open(src).convert("RGBA")
    bbox = im.split()[3].getbbox() if bg is None else None
    if bbox: im = im.crop(bbox)
    im.save(dst)
REAL = {
    "cover_render": (ROOT + "Presentacion_Blender/Fotos_Transparentes/01_Conjunto_montado_Camara_Isometrica.png", True),
    "base_render": (ROOT + "Presentacion_Blender/Fotos_Transparentes/01_Conjunto_montado_Camara_Frontal.png", True),
    "planetario_render": (ROOT + "Presentacion_Blender/Fotos_Transparentes/05_Planetario_en_corte_Camara_Isometrica.png", True),
    "gripper_render": (ROOT + "Presentacion_Blender/Fotos_Transparentes/02_Gripper_sujetando_Camara_Isometrica.png", True),
    "despiece_render": (ROOT + "Presentacion_Blender/Fotos_Transparentes/06_Planetario_despiece_Camara_Isometrica.png", True),
}
for k, (src, alpha) in REAL.items():
    crop_alpha(src, FIG + k + ".png")
# cortes A-A abierto/cerrado lado a lado
a = Image.open(ROOT + "Parte 7 - Gripper/Figuras/Gripper_Abierto_Corte_A_A.png").convert("RGB")
b = Image.open(ROOT + "Parte 7 - Gripper/Figuras/Gripper_Cerrado_Corte_A_A.png").convert("RGB")
w = Image.new("RGB", (a.width + b.width + 40, max(a.height, b.height)), (0x2B, 0x34, 0x40))
w.paste(a, (0, 0)); w.paste(b, (a.width + 40, 0)); w.thumbnail((1600, 1600)); w.save(FIG + "gripper_cortes.png")

def eq_png(n, eqs):
    fig = plt.figure(figsize=(6, 0.62 * len(eqs)))
    for i, e in enumerate(eqs):
        fig.text(0.0, 1 - (i + 0.5) / len(eqs), e, fontsize=19, color="#0F2740", va="center", ha="left")
    p = FIG + f"eq{n:02d}.png"
    fig.savefig(p, dpi=220, bbox_inches="tight", pad_inches=0.06, transparent=True); plt.close(fig)
    return p

def fit(path, bx, by, bw, bh, align="center"):
    im = Image.open(path); ar = im.width / im.height
    w = bw; h = w / ar
    if h > bh: h = bh; w = h * ar
    x = bx + (bw - w) / 2 if align == "center" else bx
    y = by + (bh - h) / 2 if align == "center" else by
    return dict(path=path.replace("\\", "/"), left=round(x, 3), top=round(y, 3), width=round(w, 3), height=round(h, 3))

plan = []
for s in S:
    n = s["n"]; kind = s.get("kind", "std"); P = {"n": n, "kind": kind, "title": s["title"]}
    if kind == "std":
        if s.get("img2"):
            P["fig"] = fit(FIG + s["fig"] + ".png", 0.45, 1.6, 4.45, 4.45)
            P["img2"] = fit(FIG + s["img2"] + ".png", 4.95, 1.6, 2.2, 4.45)
        else:
            P["fig"] = fit(FIG + s["fig"] + ".png", 0.45, 1.6, 6.65, 4.45)
        y = 1.62
        if s.get("eq"):
            P["eq"] = fit(eq_png(n, s["eq"]), 7.35, y, 5.5, 0.62 * len(s["eq"]) + 0.15, align="left")
            y = P["eq"]["top"] + P["eq"]["height"] + 0.12
        if s.get("table"):
            rows = len(s["table"]); th = 0.34 * rows
            P["table"] = dict(top=round(y, 2), height=round(th, 2)); y += th + 0.12
        if s.get("res"):
            P["res_top"] = round(y, 2); P["res_h"] = round(5.45 - y, 2)
    elif kind == "wide":
        bh = 3.55 if s.get("res") else 4.45
        P["fig"] = fit(FIG + s["fig"] + ".png", 0.45, 1.6, 12.4, bh)
        if s.get("res"): P["res_top"] = round(P["fig"]["top"] + P["fig"]["height"] + 0.1, 2)
    plan.append(P)
json.dump(plan, open(os.path.join(os.path.dirname(__file__), "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
for P, s in zip(plan, S):
    line = f'{P["n"]:02d} {P["kind"]}'
    for k in ["fig", "img2", "eq"]:
        if k in P: line += f' | {k}: {os.path.basename(P[k]["path"])} L{P[k]["left"]} T{P[k]["top"]} W{P[k]["width"]}'
    if "table" in P: line += f' | table T{P["table"]["top"]} H{P["table"]["height"]}'
    if "res_top" in P: line += f' | res T{P["res_top"]} H{P.get("res_h")}'
    print(line)
