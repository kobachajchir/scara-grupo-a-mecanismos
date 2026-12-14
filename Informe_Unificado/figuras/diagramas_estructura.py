"""Diagramas del estado de carga de eslabones y árboles del informe."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter


HERE = Path(__file__).resolve().parent
b = json.loads((HERE.parent / "calculo/resultados.json").read_text())["base"]
plt.rcParams.update({"font.family": "STIXGeneral", "mathtext.fontset": "stix", "font.size": 11})
comma = FuncFormatter(lambda value, _: f"{value:g}".replace(".", ","))


def save(fig, stem):
    fig.savefig(HERE / (stem + ".pdf"), bbox_inches="tight")
    fig.savefig(HERE / (stem + ".png"), bbox_inches="tight", dpi=160)
    plt.close(fig)


for i in (1, 2):
    rows = b["diagramas_eslabones"][f"esl{i}"]
    x, *series = zip(*rows)
    fig, axes = plt.subplots(3, 2, figsize=(7.35, 5.6), sharex=True, layout="constrained")
    labels = (r"$N$ [N]", r"$V_y$ [N]", r"$V_z$ [N]",
              r"$M_y$ [N·m]", r"$M_z$ [N·m]", r"$T$ [N·m]")
    for ax, label, y in zip(axes.flat, labels, series):
        ax.fill_between(x, y, color="#e5eff8")
        ax.plot(x, y, color="#1f5fa8", linewidth=1.8)
        ax.axhline(0, color="#6b7280", linewidth=.7)
        ax.set_title(label, loc="left")
        ax.yaxis.set_major_formatter(comma)
        ax.grid(axis="y", alpha=.25)
        ax.set(xlim=(0, x[-1]))
        ax.spines[["top", "right"]].set_visible(False)
    for ax in axes[-1]:
        ax.set_xlabel(f"Distancia desde A{i} [mm]")
    save(fig, f"f63_diagramas_eslabon{i}")


fig, axs = plt.subplots(1, 2, figsize=(7.35, 3.3), layout="constrained")
for ax, i, spacing, overhang in zip(axs, (1, 2), (40, 20), (60, 35)):
    ax.set_title(f"Árbol A{i}", loc="left", fontweight="bold")
    ax.plot((0, 0), (-10, spacing + overhang + 10), linewidth=5, color="#718096")
    for j, z in enumerate((0, spacing)):
        ax.plot(0, z, marker="^", markersize=10, color="#1f5fa8", markeredgecolor="white", markeredgewidth=.9)
        ax.text(-3, z, ("Apoyo inferior", "Apoyo superior")[j], va="center", ha="right")
    z = spacing + overhang
    ax.annotate("", xy=(15, z), xytext=(0, z),
                arrowprops={"arrowstyle": "-|>", "color": "#982b2b", "lw": 1.8})
    lateral = b["Frv"] if i == 1 else b["belt_radial_e"]
    ax.text(17, z, f"{lateral:.0f} N", va="center", color="#982b2b")
    ax.text(17, z-8, ("Fuerza del brazo", "Tiro radial de la correa")[i-1], va="center", fontsize=9)
    ax.text(11, spacing*.44, f"Entre apoyos: {spacing} mm", va="center", fontsize=9)
    ax.text(-22, spacing + overhang*.5, f"Voladizo: {overhang} mm", va="center", ha="center",
            rotation=90, fontsize=9)
    M, T = b[f"arb{i}_M"], b[f"arb{i}_T"]
    ax.text(0, -20, f"M = {M:.1f} N·m    T = {T:.1f} N·m".replace(".", ","), ha="center")
    ax.set(xlim=(-38, 59), ylim=(-28, z+11))
    ax.axis("off")
save(fig, "f64_arboles_cargas")


fig, ax = plt.subplots(figsize=(6.4, 1.9), layout="constrained")
largo = b["gear_w_trial"] + b["planet_ax_gap"]
brazo = b["planet_pin_lever"]
diametro = b["planet_pin_d"]
ax.add_patch(Rectangle((-12, -13), 12, 26, facecolor="#edf2f7", edgecolor="#718096", hatch="//"))
ax.add_patch(Rectangle((-10, -diametro/2), largo + 10, diametro, facecolor="#d8e6f6", edgecolor="#1f5fa8"))
ax.plot((-11, largo + 4), (0, 0), color="#718096", linestyle="--", linewidth=.7)
ax.plot(0, 0, marker="o", color="#1f5fa8", markersize=4)
ax.annotate("", xy=(brazo, 0), xytext=(brazo, 15),
            arrowprops={"arrowstyle": "-|>", "color": "#982b2b", "lw": 1.8})
ax.text(brazo + 2, 13, f'{b["f3e"]:.0f} N', color="#982b2b")
ax.text(-16, 15, "Porta", ha="center")
ax.text(0, 15, "Sección crítica", ha="center")
ax.annotate("", xy=(brazo, -15), xytext=(0, -15), arrowprops={"arrowstyle": "<->"})
ax.vlines([0, brazo], -16, -7.5, color="#718096", linewidth=.7)
ax.text(brazo / 2, -20, f"{brazo:.1f} mm".replace(".", ","), ha="center")
ax.text(largo + 3, 0, f"Ø{diametro:.0f} mm", va="center")
ax.set(xlim=(-25, largo + 20), ylim=(-23, 20), aspect="equal")
ax.axis("off")
save(fig, "f52_perno_planeta")
