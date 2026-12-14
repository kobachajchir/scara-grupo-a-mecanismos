"""Esquema de cargas del eje solar R03 con el 6206 (Etapa 4 C) y su diagrama de momento flector."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
b = json.loads((HERE.parent / "calculo/resultados.json").read_text(encoding="utf8"))["base"]
plt.rcParams.update({"font.family": "STIXGeneral", "mathtext.fontset": "stix", "font.size": 10.5})
f = lambda x, d=0: f"{x:.{d}f}".replace(".", ",")
AZ, RO, GR = "#1f5fa8", "#982b2b", "#718096"

xa, xb, xF = b["sol_xa"], b["sol_xb"], b["sol_xF"]
F, Ra, Rb, T = b["r6206"], b["sol_Rac"], b["sol_R6206"], b["Mtse"]
fig, (ax, am) = plt.subplots(2, 1, figsize=(7.35, 4.6), sharex=True, layout="constrained",
                             gridspec_kw={"height_ratios": (1.55, 1)})

# Perfil del eje (x desde el extremo de la espiga, mm).
for x0, L, d in ((0, 26, 20), (26, 35.1, 30), (61.1, 90, 22.36)):
    ax.add_patch(Rectangle((x0, -d / 2), L, d, facecolor="#d8e6f6", edgecolor=AZ, linewidth=1))
ax.text(13, 12, "Espiga Ø20\nchavetero 6×22", ha="center", va="bottom", fontsize=8.5)
ax.text(56, 17, "Asiento Ø30 k5", ha="center", va="bottom", fontsize=8.5)
ax.text(106.1, -15, "Solar z = 13 (Ø fondo 22,36)", ha="center", va="top", fontsize=8.5)
ax.add_patch(Rectangle((xb - 8, 15), 16, 6, facecolor="#edf2f7", edgecolor=GR, hatch="//"))
ax.add_patch(Rectangle((xb - 8, -21), 16, 6, facecolor="#edf2f7", edgecolor=GR, hatch="//"))
ax.text(xb, 23, "6206", ha="center", va="bottom", fontsize=9)
for xr in (xb - 9.6, xb + 8):
    ax.add_patch(Rectangle((xr, -16.2), 1.6, 32.4, facecolor=GR, edgecolor="none"))
ax.text(xb + 10, -19, "DIN 471", fontsize=8, color=GR, va="top")
ax.plot((-4, 155), (0, 0), color=GR, linestyle="-.", linewidth=.6)

# Apoyos y cargas.
for x, lab in ((xa, "Acople (libre)"), (xb, "6206 (fijo)")):
    ax.plot(x, -36, marker="^", markersize=10, color=AZ, markeredgecolor="white")
    ax.text(x, -43, lab, ha="center", va="top", fontsize=8.5)
ax.annotate("", xy=(xF, 11.2), xytext=(xF, 34), arrowprops={"arrowstyle": "-|>", "color": RO, "lw": 1.8})
ax.text(xF + 2, 30, f"$F_r=0{{,}}2\\,F_n$ = {f(F, 1)} N", color=RO)
ax.annotate("", xy=(xa, -31), xytext=(xa, -11), arrowprops={"arrowstyle": "-|>", "color": AZ, "lw": 1.4})
ax.text(xa - 2, -24, f"{f(Ra)} N", color=AZ, ha="right", fontsize=9)
ax.annotate("", xy=(xb - 3, -16), xytext=(xb - 3, -33), arrowprops={"arrowstyle": "-|>", "color": AZ, "lw": 1.4})
ax.text(xb - 5, -27, f"{f(Rb)} N", color=AZ, fontsize=9, ha="right")
ax.text(xa, 31, f"$T$ = {f(T, 2)} N·m (acople)", ha="center", color=RO, fontsize=9)
ax.text(xF, -26, f"$T$ = {f(T, 2)} N·m (engrane)", ha="center", color=RO, fontsize=9)
for x0, x1, y, lab in ((xa, xb, 42, f(xb - xa)), (xb, xF, 42, f(xF - xb, 1))):
    ax.annotate("", xy=(x1, y), xytext=(x0, y), arrowprops={"arrowstyle": "<->", "lw": .8})
    ax.text((x0 + x1) / 2, y + 1.5, lab + " mm", ha="center", fontsize=8.5)
ax.set(xlim=(-6, 160), ylim=(-55, 49))
ax.axis("off")

# Momento flector.
xs = (0, xa, xb, xF, 151.1)
Ms = (0, 0, -b["sol_M"], 0, 0)
am.fill_between(xs, Ms, color="#e5eff8")
am.plot(xs, Ms, color=AZ, linewidth=1.8)
am.axhline(0, color=GR, linewidth=.7)
am.annotate(f"{f(b['sol_M'], 1)} N·m", xy=(xb, -b["sol_M"]), xytext=(xb + 6, -b["sol_M"] + 3), va="center")
am.set_ylabel("$M$ [N·m]")
am.set_xlabel("Distancia desde el extremo de la espiga [mm]")
am.spines[["top", "right"]].set_visible(False)
am.grid(axis="y", alpha=.25)
fig.savefig(HERE / "f44_eje_solar_cargas.pdf", bbox_inches="tight")
fig.savefig(HERE / "f44_eje_solar_cargas.png", bbox_inches="tight", dpi=160)
