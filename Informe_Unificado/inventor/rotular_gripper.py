"""Superpone el diagrama de fuerzas del cierre sobre el corte nativo de Inventor."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent
REPORT = HERE.parent
b = json.loads((REPORT / "calculo/resultados.json").read_text(encoding="utf-8"))["base"]
image = plt.imread(HERE / "Figuras_R01/gripper_1m_AA_detalle_R01.png")
fig, ax = plt.subplots(figsize=(8.1, 6.0))
ax.imshow(image, extent=(0, 1, 1, 0), interpolation="antialiased")
ax.set(xlim=(-.13, 1.14), ylim=(1.02, -.02), aspect="equal")
ax.axis("off")
def label(text, point, origin):
    ax.annotate(text, point, xytext=origin, va="center", fontsize=11, color="#132736",
                bbox=dict(facecolor="white", edgecolor="none", alpha=.92, pad=2),
                arrowprops=dict(arrowstyle="-", color="#263c48", lw=1.2))

label("Tirante M8", (.50, .29), (.05, .10))
label("Cono de bloqueo\nØ58 mm · semiángulo 12°", (.62, .42), (.74, .28))
label("Lengüeta", (.40, .52), (-.055, .47))
label("Cono de desbloqueo", (.55, .56), (.73, .75))
label("Guía de la mordaza", (.74, .62), (.75, .91))

joint = (.62, .51)
for text, point, offset, color in (
    (f"$N_h$ = {b['Nh']:.0f} N", (.48, .51), (.45, .43), "#bb1e2d"),
    (f"$V_c$ = {b['Vc']:.0f} N", (.62, .69), (.62, .72), "#164f92"),
):
    ax.annotate("", xy=point, xytext=joint,
                arrowprops=dict(arrowstyle="-|>", color=color, linewidth=2.2))
    ax.text(*offset, text, fontsize=11, color=color, ha="center",
            bbox=dict(facecolor="white", edgecolor="none", alpha=.94, pad=2))

fig.savefig(REPORT / "figuras/f72_fuerzas.pdf", bbox_inches="tight", pad_inches=.04)
fig.savefig(REPORT / "figuras/f72_fuerzas.png", bbox_inches="tight", pad_inches=.04, dpi=150)
