# Genera los diagramas técnicos de la presentación SCARA Grupo A.
# Todos los valores numéricos provienen del mapa de cálculos / inventario del borrador.
import os, sys, math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (FancyArrowPatch, Circle, Rectangle, Polygon, Arc,
                                FancyBboxPatch, Wedge, Ellipse)

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

NAVY = "#0F2740"; GRAPH = "#2B3440"; BLUE = "#1F6FB2"; LBLUE = "#9CC3E6"
ORANGE = "#E8772E"; GREEN = "#2E9E5B"; AMBER = "#E0A526"; RED = "#C8423B"
LG = "#F3F5F8"; MG = "#C9D1DB"; DG = "#6B7580"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11, "mathtext.fontset": "dejavusans",
                     "axes.edgecolor": MG, "axes.labelcolor": GRAPH, "xtick.color": GRAPH,
                     "ytick.color": GRAPH, "axes.spines.top": False, "axes.spines.right": False})

def save(fig, name, transparent=False):
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=200, bbox_inches="tight",
                pad_inches=0.05, transparent=transparent, facecolor="white" if not transparent else "none")
    plt.close(fig)

def canvas(w=6.4, h=4.8, xlim=(0, 10), ylim=(0, 7.5)):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal"); ax.axis("off")
    return fig, ax

def arrow(ax, p, q, c=ORANGE, lw=2.4, ms=16, style="-|>", z=5, ls="-"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=ms, color=c, lw=lw, zorder=z, linestyle=ls))

def dim(ax, p, q, text, off=0.0, c=GRAPH, fs=10, rot=None, side=1):
    p = np.array(p, float); q = np.array(q, float)
    d = q - p; n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
    a, b = p + n * off, q + n * off
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="<|-|>", mutation_scale=9, color=c, lw=0.9))
    if off:
        ax.plot([p[0], a[0]], [p[1], a[1]], color=c, lw=0.5, ls=":")
        ax.plot([q[0], b[0]], [q[1], b[1]], color=c, lw=0.5, ls=":")
    m = (a + b) / 2 + n * 0.22 * side
    ang = rot if rot is not None else math.degrees(math.atan2(d[1], d[0]))
    if ang > 90: ang -= 180
    if ang < -90: ang += 180
    ax.text(m[0], m[1], text, ha="center", va="center", fontsize=fs, color=c, rotation=ang,
            bbox=dict(fc="white", ec="none", pad=0.6))

def cm_symbol(ax, x, y, r=0.16):
    ax.add_patch(Circle((x, y), r, fc="white", ec=GRAPH, lw=1.2, zorder=8))
    ax.add_patch(Wedge((x, y), r, 0, 90, fc=GRAPH, zorder=9))
    ax.add_patch(Wedge((x, y), r, 180, 270, fc=GRAPH, zorder=9))

def joint(ax, x, y, r=0.22, c=NAVY, label=None, lo=(0.3, 0.3)):
    ax.add_patch(Circle((x, y), r, fc="white", ec=c, lw=2, zorder=7))
    ax.add_patch(Circle((x, y), r * 0.35, fc=c, zorder=8))
    if label:
        ax.text(x + lo[0], y + lo[1], label, fontsize=11, color=c, fontweight="bold", zorder=9)

def moment(ax, c, r, a0, a1, color=BLUE, label=None, lw=2.2, lpos=None):
    ax.add_patch(Arc(c, 2 * r, 2 * r, theta1=a0, theta2=a1, color=color, lw=lw, zorder=6))
    t = math.radians(a1); p = (c[0] + r * math.cos(t), c[1] + r * math.sin(t))
    tang = (-math.sin(t), math.cos(t))
    arrow(ax, (p[0] - tang[0] * 0.05, p[1] - tang[1] * 0.05), (p[0] + tang[0] * 0.15, p[1] + tang[1] * 0.15), c=color, lw=lw, ms=14)
    if label:
        lp = lpos or (c[0] + r * 1.25 * math.cos(math.radians((a0 + a1) / 2)), c[1] + r * 1.25 * math.sin(math.radians((a0 + a1) / 2)))
        ax.text(*lp, label, color=color, fontsize=11, fontweight="bold", ha="center", va="center")

def box(ax, x, y, w, h, text, fc=LG, ec=MG, tc=GRAPH, fs=10, bold=False, r=0.12):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.02,rounding_size={r}", fc=fc, ec=ec, lw=1.2, zorder=3))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=tc,
            fontweight="bold" if bold else "normal", zorder=4, wrap=True)

def hbar(name, labels, values, colors, unit="", xlabel="", w=6.4, h=3.6, fmt="{:.4g}", ref=None, reflabel=None, xlim=None, logx=False, note=None):
    fig, ax = plt.subplots(figsize=(w, h))
    y = np.arange(len(labels))[::-1]
    ax.barh(y, values, color=colors, height=0.58, zorder=3)
    if logx: ax.set_xscale("log")
    mx = max(values)
    for yi, v in zip(y, values):
        ax.text(v * (1.03 if logx else 1) + (0 if logx else mx * 0.015), yi, fmt.format(v) + (" " + unit if unit else ""),
                va="center", fontsize=11, color=GRAPH, fontweight="bold")
    ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=11)
    ax.set_xlabel(xlabel); ax.grid(axis="x", color="#E6EAEF", zorder=0)
    if xlim: ax.set_xlim(*xlim)
    else: ax.set_xlim(0 if not logx else None, mx * (1.3 if not logx else 8))
    if ref is not None:
        ax.axvline(ref, color=RED, lw=1.6, ls="--", zorder=4)
        if reflabel: ax.text(ref, y.max() + 0.55, reflabel, color=RED, fontsize=10, ha="center")
    if note: ax.text(0, -0.9, note, transform=ax.get_yaxis_transform(), fontsize=9, color=DG)
    ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    save(fig, name)

# ---------------------------------------------------------------- portada: SCARA isométrico esquemático
def cover():
    fig = plt.figure(figsize=(6, 6))
    ax = fig.add_subplot(111, projection="3d")
    ax.set_box_aspect((1, 1, 1)); ax.axis("off")
    ax.view_init(elev=22, azim=-58)
    def cyl(x, y, z0, z1, r, col, n=40):
        t = np.linspace(0, 2 * np.pi, n); zz = np.array([z0, z1])
        T, Z = np.meshgrid(t, zz)
        ax.plot_surface(x + r * np.cos(T), y + r * np.sin(T), Z, color=col, shade=True, alpha=1, linewidth=0)
        X = x + r * np.cos(t); Y = y + r * np.sin(t)
        ax.plot_trisurf(np.r_[x, X], np.r_[y, Y], np.r_[z1, np.full(n, z1)], color=col, linewidth=0)
    def bar(p0, p1, z0, z1, wdt, col):
        p0 = np.array(p0); p1 = np.array(p1); d = p1 - p0; n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * wdt / 2
        pts = [p0 + n, p1 + n, p1 - n, p0 - n]
        from mpl_toolkits.mplot3d.art3d import Poly3DCollection
        faces = []
        top = [(*p, z1) for p in pts]; bot = [(*p, z0) for p in pts]
        faces += [top, bot]
        for i in range(4):
            j = (i + 1) % 4
            faces.append([bot[i], bot[j], top[j], top[i]])
        ax.add_collection3d(Poly3DCollection(faces, facecolor=col, edgecolor="#0a1a2a", lw=0.3))
    # base
    bar((-150, 0), (150, 0), 0, 25, 300, "#5C8FB8")
    cyl(0, 0, 25, 520, 60, "#3E7CB1")
    cyl(0, 0, 520, 600, 72, "#0F2740")
    phi1 = math.radians(25); P2 = (475 * math.cos(phi1), 475 * math.sin(phi1))
    bar((0, 0), P2, 560, 620, 110, "#C9D1DB")
    cyl(P2[0], P2[1], 560, 680, 58, "#0F2740")
    phi2 = math.radians(80); P = (P2[0] + 275 * math.cos(phi2), P2[1] + 275 * math.sin(phi2))
    bar(P2, P, 625, 675, 90, "#DDE3EA")
    cyl(P[0], P[1], 300, 760, 14, "#8A96A3")
    cyl(P[0], P[1], 250, 300, 40, ORANGE)
    lab = dict(fontsize=13, fontweight="bold")
    ax.text(0, -40, 700, "A1 (R)", color=BLUE, **lab)
    ax.text(P2[0], P2[1] - 30, 760, "A2 (R)", color=BLUE, **lab)
    ax.text(P[0] + 60, P[1], 520, "A3 (P)\nZ", color=ORANGE, **lab)
    ax.text(P[0] + 60, P[1], 230, "A4 (R)", color=GREEN, **lab)
    ax.set_xlim(-250, 650); ax.set_ylim(-250, 650); ax.set_zlim(0, 800)
    save(fig, "f01_scara_iso", transparent=True)

# ---------------------------------------------------------------- s02 esquema cinemático lateral
def s02():
    fig, ax = canvas(6.4, 4.8, (0, 10), (0, 7.4))
    ax.add_patch(Rectangle((0.6, 0.3), 2.6, 0.35, fc=GRAPH))
    ax.add_patch(Rectangle((1.55, 0.65), 0.7, 3.9, fc=LBLUE, ec=NAVY, lw=1.5))
    ax.text(1.9, 2.4, "Columna", rotation=90, ha="center", va="center", color=NAVY, fontsize=10)
    # A1 symbol
    ax.add_patch(Rectangle((1.45, 4.55), 0.9, 0.45, fc="white", ec=NAVY, lw=2))
    ax.add_patch(Rectangle((1.6, 5.0), 4.3, 0.42, fc="#DDE3EA", ec=NAVY, lw=1.5))
    ax.text(3.75, 5.21, "Eslabón 1 · L1 = 475 mm", ha="center", va="center", fontsize=9.5, color=NAVY)
    ax.add_patch(Rectangle((5.5, 5.42), 0.9, 0.4, fc="white", ec=NAVY, lw=2))
    ax.add_patch(Rectangle((5.6, 5.82), 3.0, 0.38, fc="#EEF1F5", ec=NAVY, lw=1.5))
    ax.text(7.1, 6.01, "Eslabón 2 · L2 = 275 mm", ha="center", va="center", fontsize=9.5, color=NAVY)
    # prismatic Z
    ax.add_patch(Rectangle((8.05, 2.0), 0.22, 4.7, fc="#8A96A3", ec=GRAPH))
    ax.add_patch(Rectangle((7.85, 5.6), 0.62, 0.9, fc="white", ec=ORANGE, lw=2))
    ax.add_patch(Rectangle((7.8, 1.45), 0.72, 0.55, fc=ORANGE, ec=GRAPH))
    ax.text(8.16, 1.0, "Gripper", ha="center", fontsize=9.5, color=GRAPH)
    for x, y, t, c in [(1.9, 4.78, "A1", BLUE), (5.95, 5.62, "A2", BLUE)]:
        ax.plot([x, x], [y - 0.6, y + 1.4], color=c, lw=1, ls="-.")
        ax.add_patch(Arc((x, y + 1.25), 0.9, 0.3, theta1=200, theta2=340, color=c, lw=2))
        arrow(ax, (x + 0.38, y + 1.18), (x + 0.48, y + 1.22), c=c, lw=2, ms=12)
        ax.text(x - 0.75, y + 1.35, t, color=c, fontsize=13, fontweight="bold")
    arrow(ax, (8.9, 3.0), (8.9, 4.6), c=ORANGE, style="<|-|>")
    ax.text(9.05, 3.8, "A3\nZ", color=ORANGE, fontsize=12, fontweight="bold", va="center")
    ax.add_patch(Arc((8.16, 1.72), 1.3, 0.35, theta1=200, theta2=340, color=GREEN, lw=2))
    arrow(ax, (8.7, 1.62), (8.82, 1.68), c=GREEN, lw=2, ms=12)
    ax.text(8.95, 1.35, "A4", color=GREEN, fontsize=13, fontweight="bold")
    ax.text(0.6, 0.0, "Ejes A1, A2 y A4 verticales y paralelos · A3 traslación vertical", fontsize=9.5, color=DG)
    save(fig, "f02_cinematica")

# ---------------------------------------------------------------- s03 espacio de trabajo
def s03():
    fig, ax = canvas(5.6, 5.4, (-8.6, 8.6), (-6.2, 8.6))
    th = np.linspace(-0.25 * np.pi, 1.25 * np.pi, 200)
    Ro, Ri = 7.5, 2.0
    xs = np.r_[Ro * np.cos(th), Ri * np.cos(th[::-1])]; ys = np.r_[Ro * np.sin(th), Ri * np.sin(th[::-1])]
    ax.add_patch(Polygon(np.c_[xs, ys], fc="#DCEAF7", ec=BLUE, lw=1.5))
    joint(ax, 0, 0, 0.35, label="A1", lo=(0.4, -0.6))
    dim(ax, (0, 0), (Ro * math.cos(math.radians(30)), Ro * math.sin(math.radians(30))), "R_máx = 750 mm", side=1)
    dim(ax, (0, 0), (Ri * math.cos(math.radians(150)), Ri * math.sin(math.radians(150))), "", side=1, fs=9)
    ax.text(-4.2, 1.6, "R_mín = 200 mm", fontsize=9.5, color=GRAPH)
    ax.text(0, 4.8, "Área de trabajo\n(anillo R_mín – R_máx)", ha="center", color=NAVY, fontsize=11, fontweight="bold")
    ax.text(0, -6.0, "Carrera vertical Z = 525 mm (perpendicular al plano)", ha="center", fontsize=9.5, color=DG)
    save(fig, "f03_workspace")

# ---------------------------------------------------------------- s04 mapa de dependencias
def s04():
    fig, ax = canvas(12.2, 5.3, (0, 24), (0, 10.4))
    cols = [NAVY, BLUE, "#2F8F9D", "#6A5ACD", "#8E6C3A", "#B5523B", GREEN]
    nodes = {
        "G1a": (0.3, 7.6, "1.1 Parámetros\ny geometría", 0), "G1b": (0.3, 4.6, "1.2 Cinemática\ny pose crítica", 0),
        "G1c": (4.6, 6.1, "1.3 Dinámica\nSteiner · cargas", 0),
        "G2a": (10.2, 8.9, "2.1 Bulones M8\ny brida", 1), "G2b": (10.2, 7.25, "2.2 Soldadura\ncolumna-base", 1),
        "G3": (10.2, 5.6, "3. Juntas\nprecargadas D1/D2", 2), "G4": (10.2, 3.95, "4. Rodamientos A1\n(en O) + 6206", 3),
        "G5a": (10.2, 2.3, "5.1 Planetario 6:1\n+ motor A1", 4), "G5b": (4.6, 1.3, "5.2 Correa 2:1\n+ motor A2", 4),
        "G6": (15.8, 3.2, "6. Actuador Z ·\nrigidez · modal", 5), "G7": (19.9, 6.4, "7. Gripper\nfail-safe", 6),
        "VER": (19.9, 1.0, "Matriz de\nverificación", 0),
    }
    W_, H_ = 3.6, 1.3
    for k, (x, y, t, ci) in nodes.items():
        box(ax, x, y, W_, H_, t, fc=cols[ci], ec=cols[ci], tc="white", fs=10.5, bold=True)
    def c(k, side):
        x, y = nodes[k][0], nodes[k][1]
        return {"r": (x + W_, y + H_ / 2), "l": (x, y + H_ / 2), "t": (x + W_ / 2, y + H_), "b": (x + W_ / 2, y)}[side]
    def link(a, sa, b, sb, lab=None, col=DG, rad=0.0):
        p, q = c(a, sa), c(b, sb)
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=12, color=col, lw=1.3,
                                     connectionstyle=f"arc3,rad={rad}", zorder=2))
        if lab:
            m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            ax.text(m[0], m[1] + 0.15, lab, fontsize=8.5, color=ORANGE, ha="center", va="bottom", fontweight="bold",
                    bbox=dict(fc="white", ec="none", pad=0.3))
    link("G1a", "b", "G1b", "t", "L1, L2, m")
    link("G1a", "r", "G1c", "l", "m1, m2, mp")
    link("G1b", "r", "G1c", "l", "d2, dp, α_f")
    for k, lab in [("G2a", "Mz, Mv, Fh"), ("G2b", "Mz, Mv, Fh, Fz"), ("G3", "Mv, Mz"), ("G4", "Fh, Fz, Mv"), ("G5a", "Mz")]:
        link("G1c", "r", k, "l", lab)
    link("G1b", "b", "G5b", "l", "ω2, α_f", rad=0.25)
    link("G5b", "r", "G6", "l", "correa A2", rad=-0.1)
    link("G5a", "r", "G6", "l", "árbol A1")
    link("G4", "r", "G6", "l")
    link("G6", "r", "G7", "b", "masa Z + gripper", rad=0.2)
    link("G1a", "t", "G7", "t", "m_pieza = 3 kg", rad=-0.18)
    for k in ["G2a", "G2b", "G3", "G6", "G7"]:
        pass
    link("G6", "b", "VER", "l", col=GREEN, rad=0.2)
    link("G7", "b", "VER", "t", col=GREEN)
    save(fig, "f04_mapa")

# ---------------------------------------------------------------- s05 ciclo metodológico
def s05():
    fig, ax = canvas(12.2, 4.6, (0, 24), (0, 9))
    steps = ["Requisitos", "Modelo\nfísico", "Cargas", "Selección", "Dimensio-\nnamiento", "Verificación", "Optimización", "Validación\nCAD-FEM"]
    cc = [NAVY, NAVY, ORANGE, BLUE, BLUE, GREEN, AMBER, "#7A8794"]
    xs = np.linspace(0.4, 21.2, 8)
    for i, (x, s) in enumerate(zip(xs, steps)):
        box(ax, x, 4.2, 2.5, 1.5, s, fc=cc[i], ec=cc[i], tc="white", fs=11, bold=True)
        if i < 7: arrow(ax, (x + 2.5, 4.95), (xs[i + 1], 4.95), c=GRAPH, lw=1.6, ms=12)
    def back(i0, i1, y, col, txt):
        x0 = xs[i0] + 1.25; x1 = xs[i1] + 1.25
        ax.plot([x0, x0, x1], [4.2, y, y], color=col, lw=1.8)
        arrow(ax, (x1, y), (x1, 4.2), c=col, lw=1.8, ms=12)
        ax.text((x0 + x1) / 2, y - 0.45, txt, ha="center", fontsize=10, color=col, fontweight="bold")
    back(5, 4, 3.0, RED, "(1) Fricción D1/D2 NO verifica → revisar precarga")
    back(5, 1, 1.4, AMBER, "(2) f_n < 25–30 Hz → correa HTD 5M, árbol A1 Ø45 (propuestas)")
    ax.plot([xs[7] + 1.25, xs[7] + 1.25], [5.7, 7.4], color="#7A8794", lw=1.8, ls="--")
    ax.plot([xs[7] + 1.25, xs[5] + 1.25], [7.4, 7.4], color="#7A8794", lw=1.8, ls="--")
    arrow(ax, (xs[5] + 1.25, 7.4), (xs[5] + 1.25, 5.7), c="#7A8794", lw=1.8, ms=12)
    ax.text((xs[5] + xs[7]) / 2 + 1.25, 7.65, "(3) Contraste analítico ↔ FEM (pendiente)", ha="center", fontsize=10, color="#5A6672", fontweight="bold")
    save(fig, "f05_metodo")

# ---------------------------------------------------------------- s06 geometría extendida / plegada
def s06():
    fig, ax = canvas(6.4, 4.6, (-1, 9.2), (-3.4, 3.8))
    s = 0.01
    L1, L2 = 475 * s, 275 * s
    joint(ax, 0, 0, 0.25, label="A1", lo=(-0.3, 0.35))
    ax.plot([0, L1], [1.6, 1.6], color=NAVY, lw=9, solid_capstyle="round")
    ax.plot([L1, L1 + L2], [1.6, 1.6], color=BLUE, lw=7, solid_capstyle="round")
    for x in [0, L1]: ax.add_patch(Circle((x, 1.6), 0.14, fc="white", ec=NAVY, lw=1.5, zorder=8))
    ax.text(0, 2.25, "Extendido", fontsize=11, color=NAVY, fontweight="bold")
    dim(ax, (0, 2.0), (L1 + L2, 2.0), "L1 + L2 = R_máx = 750 mm", off=0.55)
    ax.plot([0, L1], [-1.6, -1.6], color=NAVY, lw=9, solid_capstyle="round")
    ax.plot([L1, L1 - L2], [-1.75, -1.75], color=BLUE, lw=7, solid_capstyle="round")
    ax.text(0, -0.95, "Plegado", fontsize=11, color=NAVY, fontweight="bold")
    dim(ax, (0, -2.2), (L1 - L2, -2.2), "L1 − L2 = R_mín = 200", off=-0.4, side=-1, fs=9.5)
    dim(ax, (0, -2.6), (L1, -2.6), "L1 = 475", off=-0.6, side=-1, fs=9.5)
    ax.plot([0, 0], [-3, 2.8], color=MG, lw=0.8, ls="-.")
    save(fig, "f06_geometria")

# ---------------------------------------------------------------- s07 eslabones con CM
def s07():
    fig, ax = canvas(6.4, 4.4, (-0.6, 9.4), (-1.5, 5.4))
    s = 0.0115
    L1, L2 = 475 * s, 275 * s
    ax.add_patch(FancyBboxPatch((0, 3.2), L1, 0.6, boxstyle="round,pad=0,rounding_size=0.3", fc="#DDE3EA", ec=NAVY, lw=1.8))
    cm_symbol(ax, L1 / 2, 3.5)
    ax.text(L1 / 2, 4.15, "m1 = λ1·L1 = 16.6 × 0.475 = 7.885 kg", ha="center", fontsize=10.5, color=NAVY, fontweight="bold")
    dim(ax, (0, 3.0), (L1, 3.0), "L1 = 475 mm", off=-0.35, side=-1)
    dim(ax, (0, 1.95), (L1 / 2, 1.95), "d1 = L1/2 = 237.50 mm", off=0, side=-1, fs=9.5)
    ax.add_patch(FancyBboxPatch((0, 0.1), L2, 0.5, boxstyle="round,pad=0,rounding_size=0.25", fc="#EEF1F5", ec=BLUE, lw=1.8))
    cm_symbol(ax, L2 / 2, 0.35)
    ax.text(0, 0.95, "m2 = λ2·L2 = 11.5 × 0.275 = 3.1625 kg", ha="left", fontsize=10.5, color=BLUE, fontweight="bold")
    dim(ax, (0, -0.1), (L2, -0.1), "L2 = 275 mm", off=-0.35, side=-1)
    ax.text(L2 + 0.3, 0.25, "CM en L/2 (distribución uniforme)", fontsize=9.5, color=DG)
    save(fig, "f07_eslabones")

# ---------------------------------------------------------------- s08/s09 pose crítica
P2 = np.array([82.48, 467.78]); P = np.array([46.59, 740.43])
CM2 = P2 + 137.5 * np.array([math.cos(math.radians(97.5)), math.sin(math.radians(97.5))])
def pose(name, detailed):
    fig, ax = plt.subplots(figsize=(5.8, 5.6))
    ax.set_aspect("equal"); ax.set_xlim(-480, 330); ax.set_ylim(-80, 830)
    ax.axhline(0, color=MG, lw=0.8); ax.axvline(0, color=MG, lw=0.8)
    ax.set_xlabel("X [mm]"); ax.set_ylabel("Y [mm]"); ax.grid(color="#EEF1F4")
    ax.plot([0, P2[0]], [0, P2[1]], color=NAVY, lw=8, solid_capstyle="round", zorder=3)
    ax.plot([P2[0], P[0]], [P2[1], P[1]], color=BLUE, lw=6, solid_capstyle="round", zorder=3)
    for q, t in [((0, 0), "A1"), (P2, "A2")]:
        ax.add_patch(Circle(q, 14, fc="white", ec=NAVY, lw=2, zorder=5))
        ax.text(q[0] + 22, q[1] - 30, t, color=NAVY, fontweight="bold", fontsize=11)
    ax.add_patch(Circle(P, 16, fc=ORANGE, ec=GRAPH, zorder=5))
    ax.add_patch(Arc((0, 0), 170, 170, theta1=0, theta2=80, color=BLUE, lw=1.6))
    ax.text(95, 55, "φ1 = 80°", color=BLUE, fontsize=11, fontweight="bold")
    ax.plot([P2[0], P2[0] + 130], [P2[1], P2[1]], color=MG, lw=1, ls="--")
    ax.add_patch(Arc(P2, 150, 150, theta1=0, theta2=97.5, color=ORANGE, lw=1.6))
    ax.text(P2[0] + 70, P2[1] + 55, "φ2 = 97.5°\n(absoluto)", color=ORANGE, fontsize=10.5, fontweight="bold")
    ax.text(P2[0] - 110, P2[1] / 2 - 40, "L1 = 475", color=NAVY, rotation=80, fontsize=10)
    ax.text(P2[0] - 150, P2[1] + 130, "L2 = 275", color=BLUE, rotation=-82, fontsize=10)
    if detailed:
        cm_symbol(ax, CM2[0], CM2[1], 13)
        cm1 = P2 / 2; cm_symbol(ax, cm1[0], cm1[1], 13)
        ax.plot([0, CM2[0]], [0, CM2[1]], color=GREEN, lw=1.2, ls="--")
        ax.plot([0, P[0]], [0, P[1]], color=ORANGE, lw=1.2, ls="--")
        ax.text(-470, 200, "d1 = 237.50 mm\nd2 = |CM2| = 607.54 mm\ndp = |P| = 741.90 mm", fontsize=10.5, color=GRAPH,
                bbox=dict(fc=LG, ec=MG))
        ax.annotate("P2 = (82.48; 467.78)", P2, (130, 380), fontsize=10, color=NAVY, arrowprops=dict(arrowstyle="-", color=NAVY))
        ax.annotate("P = (46.59; 740.43)", P, (110, 790), fontsize=10, color=ORANGE, arrowprops=dict(arrowstyle="-", color=ORANGE))
        ax.annotate("CM2", CM2, (-260, 620), fontsize=10, color=GREEN, arrowprops=dict(arrowstyle="-", color=GREEN))
    else:
        arrow(ax, (0, 0), P2 * 0.98, c=NAVY, lw=1.2)
        ax.text(-470, 150, "P2 = L1(cos φ1, sin φ1)\nP = P2 + L2(cos φ2, sin φ2)", fontsize=10.5, color=GRAPH, bbox=dict(fc=LG, ec=MG))
    save(fig, name)

# ---------------------------------------------------------------- s10 velocidades/frenado
def s10():
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 3.6), gridspec_kw={"width_ratios": [1.4, 1]})
    ax = axs[0]
    w0 = 5.0615
    t1 = w0 / 16.5806; t2 = w0 / 49.7419
    ax.plot([0, 0.15, 0.15 + t1], [w0, w0, 0], color=BLUE, lw=2.4, label="Frenado normal α = 16.58 rad/s²")
    ax.plot([0, 0.15, 0.15 + t2], [w0, w0, 0], color=RED, lw=2.4, label="Emergencia α_f = 49.74 rad/s²")
    ax.set_xlabel("t [s] (ilustrativo)"); ax.set_ylabel("ω1 [rad/s]"); ax.set_ylim(0, 8.0)
    ax.text(0.02, w0 + 0.22, "ω1 = 5.0615 rad/s", fontsize=10, color=GRAPH)
    ax.legend(fontsize=8.5, frameon=False, loc="upper right", bbox_to_anchor=(1.0, 0.93)); ax.grid(color="#EEF1F4")
    ax = axs[1]
    ax.bar(["α normal", "α_f emerg."], [16.5806, 49.7419], color=[BLUE, RED], width=0.6)
    for i, v in enumerate([16.5806, 49.7419]): ax.text(i, v + 1.2, f"{v:.4f}", ha="center", fontsize=10.5, fontweight="bold")
    ax.set_ylabel("rad/s²"); ax.set_ylim(0, 60); ax.text(0.5, 33, "×3", fontsize=18, color=RED, fontweight="bold", ha="center")
    fig.tight_layout(); save(fig, "f10_frenado")

# ---------------------------------------------------------------- s11 inercia
def s11():
    hbar("f11_inercia", ["Eslabón 1", "Eslabón 2", "Carga en punta (mp·dp²)", "Total A1"],
         [0.5930, 1.1872, 2.7520, 4.5323], [NAVY, BLUE, ORANGE, GRAPH], fmt="{:.4f}", unit="kg·m²", xlabel="Momento de inercia respecto de A1 [kg·m²]", w=6.4, h=3.3)

# ---------------------------------------------------------------- s12 DCL fuerzas inerciales
def s12():
    fig, ax = plt.subplots(figsize=(5.4, 5.6))
    ax.set_aspect("equal"); ax.set_xlim(-420, 420); ax.set_ylim(-160, 880); ax.axis("off")
    ax.plot([0, P2[0]], [0, P2[1]], color=NAVY, lw=8, solid_capstyle="round", alpha=0.85)
    ax.plot([P2[0], P[0]], [P2[1], P[1]], color=BLUE, lw=6, solid_capstyle="round", alpha=0.85)
    ax.add_patch(Circle((0, 0), 16, fc="white", ec=NAVY, lw=2, zorder=5))
    ax.add_patch(Arc((0, 0), 150, 150, theta1=100, theta2=380, color=BLUE, lw=2.4))
    arrow(ax, (75 * math.cos(math.radians(375)), 75 * math.sin(math.radians(375))), (74 * math.cos(math.radians(385)), 74 * math.sin(math.radians(385))), c=BLUE)
    ax.text(90, -110, "Mz = I_total·α_f = 225.445 N·m", color=BLUE, fontsize=11, fontweight="bold")
    cm1 = P2 / 2
    for q, f, lab in [(cm1, 93.15, "93.15 N"), (CM2, 95.57, "95.57 N"), (P, 184.52, "184.52 N")]:
        r = np.array(q); u = np.array([-r[1], r[0]]) / np.linalg.norm(r)
        cm_symbol(ax, r[0], r[1], 13) if lab != "184.52 N" else ax.add_patch(Circle(r, 16, fc=ORANGE, zorder=6))
        arrow(ax, r, r + u * f * 1.1, c=ORANGE, lw=2.6)
        ax.text(*(r + u * f * 1.1 + np.array([-70, 18])), lab, color=ORANGE, fontsize=10.5, fontweight="bold")
    u = P / np.linalg.norm(P)
    arrow(ax, P, P - u * 120, c=RED, lw=2.2)
    ax.text(P[0] + 40, P[1] - 150, "Fc = mp·ω1²·dp\n= 95.03 N", color=RED, fontsize=10)
    ax.text(-400, 830, "Σ Fh = 373.24 N (suma de módulos)", color=ORANGE, fontsize=11, fontweight="bold")
    ax.text(-400, -150, "Vista superior · pose crítica", fontsize=9.5, color=DG)
    save(fig, "f12_dcl_inercial")

# ---------------------------------------------------------------- s13 vista lateral gravitatoria
def s13():
    fig, ax = canvas(6.4, 4.4, (-1.4, 9.2), (-1.6, 5.6))
    s = 0.01
    ax.add_patch(Rectangle((-1.0, -0.6), 2.0, 0.3, fc=GRAPH))
    ax.add_patch(Rectangle((-0.3, -0.3), 0.6, 3.6, fc=LBLUE, ec=NAVY))
    ax.add_patch(Rectangle((-0.3, 3.3), 7.6, 0.45, fc="#DDE3EA", ec=NAVY))
    for x, lab, yt, c in [(237.5 * s, "m1·g = 77.35 N", 1.7, NAVY), (607.54 * s, "m2·g = 31.02 N", 1.7, BLUE), (741.9 * s, "mp·g = 49.05 N", 1.05, ORANGE)]:
        arrow(ax, (x, 3.5), (x, 2.0), c=c, lw=2.6)
        ax.text(x, yt, lab, ha="center", fontsize=9, color=c, fontweight="bold", va="top")
    dim(ax, (0, 4.1), (2.375, 4.1), "d1 = 237.50", off=0, fs=9)
    dim(ax, (0, 4.6), (6.0754, 4.6), "d2 = 607.54", off=0, fs=9)
    dim(ax, (0, 5.1), (7.419, 5.1), "dp = 741.90 mm", off=0, fs=9)
    moment(ax, (0, -0.45), 0.75, 200, 340, color=RED)
    ax.text(1.0, -1.35, "Mv = g(m1d1 + m2d2 + mpdp) = 73.61 N·m", color=RED, fontsize=10.5, fontweight="bold")
    arrow(ax, (-0.9, 1.2), (-0.9, -0.2), c=GRAPH, lw=2)
    ax.text(-1.35, 1.5, "Fz = 157.43 N", fontsize=9.5, color=GRAPH, rotation=90)
    save(fig, "f13_vuelco")

# ---------------------------------------------------------------- s14 resultante base
def s14():
    fig, ax = canvas(5.6, 4.6, (-4.5, 4.5), (-3.3, 4.2))
    ax.add_patch(Polygon([(-3.2, -1.2), (0.8, -2.4), (3.6, -1.0), (-0.4, 0.2)], fc="#DCE6F0", ec=NAVY, lw=1.6))
    ax.add_patch(Ellipse((0.2, -1.1), 1.6, 0.7, fc=LBLUE, ec=NAVY))
    ax.add_patch(Rectangle((-0.6, -1.1), 1.6, 3.2, fc=LBLUE, ec="none"))
    ax.plot([-0.6, -0.6], [-1.1, 2.1], color=NAVY); ax.plot([1.0, 1.0], [-1.1, 2.1], color=NAVY)
    ax.add_patch(Ellipse((0.2, 2.1), 1.6, 0.7, fc="#BFD7EE", ec=NAVY))
    arrow(ax, (0.2, 3.9), (0.2, 2.5), c=GRAPH, lw=2.6); ax.text(0.4, 3.5, "Fz = 157.43 N", fontsize=10.5, fontweight="bold", color=GRAPH)
    arrow(ax, (1.0, 1.2), (3.3, 1.9), c=ORANGE, lw=2.6); ax.text(2.0, 2.15, "Fh = 373.24 N", fontsize=10.5, fontweight="bold", color=ORANGE)
    ax.add_patch(Arc((0.2, 2.1), 2.6, 1.0, theta1=200, theta2=520 - 180, color=BLUE, lw=2.4))
    arrow(ax, (1.45, 1.92), (1.5, 2.05), c=BLUE, lw=2.4)
    ax.text(-3.6, 2.6, "Mz = 225.445 N·m", fontsize=10.5, fontweight="bold", color=BLUE)
    ax.add_patch(Arc((-2.2, 0.4), 1.4, 1.4, theta1=60, theta2=300, color=RED, lw=2.4))
    arrow(ax, (-1.85, -0.2), (-1.7, -0.15), c=RED, lw=2.4)
    ax.text(-4.3, -0.9, "Mv = 73.61 N·m", fontsize=10.5, fontweight="bold", color=RED)
    ax.text(-4.3, -3.1, "Diagrama de cuerpo libre de la base (esquemático)", fontsize=9, color=DG)
    save(fig, "f14_base_dcl")

# ---------------------------------------------------------------- s15/16 patrón de bulones
BOLTS = [(-60, 65), (0, 65), (60, 65), (-60, -65), (0, -65), (60, -65)]
def bolts(name, forces):
    fig, ax = plt.subplots(figsize=(5.4, 5.0))
    ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-150, 190); ax.set_ylim(-140, 150)
    ax.add_patch(FancyBboxPatch((-105, -105), 210, 210, boxstyle="round,pad=0,rounding_size=14", fc="#E7EDF4", ec=NAVY, lw=1.6))
    ax.add_patch(Circle((0, 0), 50, fc="#BFD7EE", ec=NAVY, lw=1.4))
    ax.text(0, 0, "Columna\nØ100", ha="center", va="center", fontsize=9, color=NAVY)
    ax.plot([-140, 140], [0, 0], color=MG, lw=0.8, ls="-."); ax.plot([0, 0], [-130, 130], color=MG, lw=0.8, ls="-.")
    for (x, y) in BOLTS:
        crit = (x, y) == (60, 65)
        ax.add_patch(Circle((x, y), 6.5, fc=ORANGE if crit else "white", ec=GRAPH, lw=1.4, zorder=5))
    if not forces:
        ax.plot([0, 60], [0, 65], color=ORANGE, lw=1.4)
        ax.text(40, 20, "r_máx = 88.46", color=ORANGE, fontsize=10, rotation=47, fontweight="bold")
        dim(ax, (-60, -88), (60, -88), "120", fs=9); dim(ax, (-88, -65), (-88, 65), "L_x = 130", fs=9)
        ax.text(70, 85, "bulón crítico", color=ORANGE, fontsize=10, fontweight="bold")
        ax.text(-148, -135, "6 × M8 10.9 · agujeros Ø9 · brida SAE 1020 t = 12 mm\nDisposición reconstruida con r_máx = 88.46 mm y Σrᵢ² = 39 750 mm²",
                fontsize=8.5, color=DG)
    else:
        for (x, y) in BOLTS:
            r = np.array([x, y], float); u = np.array([-y, x]) / np.linalg.norm(r)
            L = np.linalg.norm(r) / 88.46 * 40
            arrow(ax, r, r + u * L, c=BLUE, lw=2, ms=11)
            arrow(ax, r, r + np.array([0, 1]) * 6, c=ORANGE, lw=2, ms=9) if False else None
        r = np.array([60, 65.]); u = np.array([-65, 60]) / 88.46
        arrow(ax, r, r + np.array([30, 0]), c=ORANGE, lw=2.4, ms=12)
        ax.text(95, 55, "Fh/N = 62.21 N", color=ORANGE, fontsize=9.5, fontweight="bold")
        ax.text(-140, 112, "Mz·r_máx/Σr² = 501.70 N", color=BLUE, fontsize=9.5, fontweight="bold")
        
        ax.text(-148, -132, "Fila superior: tracción por Mv → n_t = 3 bulones\nT = Mv/(n_t·L_x) = 188.74 N", fontsize=9.5, color=RED)
        ax.text(-148, 136, "V_total = 501.70 + 62.21 = 563.91 N", fontsize=10.5, color=GRAPH, fontweight="bold")
    save(fig, name)

# ---------------------------------------------------------------- s17 bulón corte+tracción
def s17():
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 4.0), gridspec_kw={"width_ratios": [1, 1.25]})
    ax = axs[0]; ax.set_xlim(0, 5); ax.set_ylim(0, 7); ax.axis("off"); ax.set_aspect("equal")
    ax.add_patch(Polygon([(1.2, 5.7), (3.8, 5.7), (3.6, 6.4), (1.4, 6.4)], fc="#8A96A3", ec=GRAPH))
    ax.add_patch(Rectangle((2.05, 1.0), 0.9, 4.7, fc="#B8C2CC", ec=GRAPH))
    for yy in np.arange(1.1, 3.0, 0.22): ax.plot([2.05, 2.95], [yy, yy + 0.1], color=GRAPH, lw=0.6)
    ax.add_patch(Rectangle((0.3, 3.3), 1.75, 1.0, fc="#DCE6F0", ec=NAVY)); ax.add_patch(Rectangle((2.95, 3.3), 1.75, 1.0, fc="#DCE6F0", ec=NAVY))
    ax.add_patch(Rectangle((0.3, 2.1), 4.4, 1.2, fc="#E8E8E8", ec=GRAPH, hatch="//"))
    ax.text(2.5, 3.8, "", fontsize=8)
    ax.plot([0, 5], [3.3, 3.3], color=RED, lw=1, ls="--"); ax.text(3.9, 3.0, "plano de corte", fontsize=8, color=RED)
    arrow(ax, (2.5, 6.4), (2.5, 7.0), c=RED, lw=2.4); ax.text(2.7, 6.65, "T = 188.74 N", color=RED, fontsize=9.5, fontweight="bold")
    arrow(ax, (0.4, 3.85), (1.9, 3.85), c=ORANGE, lw=2.4); ax.text(0.2, 4.45, "V = 563.91 N", color=ORANGE, fontsize=9.5, fontweight="bold")
    ax.text(0.2, 0.4, "M8 · As = 36.6 mm²", fontsize=9.5, color=GRAPH)
    ax = axs[1]
    labs = ["σt", "τ", "σ_VM", "Sp (10.9)"]; vals = [5.16, 15.41, 27.18, 830]
    ax.barh(labs[::-1], vals[::-1], color=[GREEN, BLUE, ORANGE, RED][::-1], height=0.55)
    ax.set_xscale("log"); ax.set_xlim(1, 4000); ax.set_xlabel("MPa (escala log)")
    for i, v in enumerate(vals[::-1]): ax.text(v * 1.12, i, f"{v:g} MPa", va="center", fontsize=10, fontweight="bold")
    ax.set_title("n = Sp / σ_VM = 830 / 27.18 = 30.54", fontsize=10.5, color=GREEN, fontweight="bold")
    ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    fig.tight_layout(); save(fig, "f17_bulon")

# ---------------------------------------------------------------- s18 agujero
def s18():
    fig, ax = canvas(6.0, 4.4, (0, 10), (0, 7.2))
    ax.add_patch(Rectangle((1, 2), 8, 3, fc="#E7EDF4", ec=NAVY, lw=1.6))
    ax.add_patch(Circle((5, 3.5), 0.75, fc="white", ec=NAVY, lw=1.6))
    ax.add_patch(Rectangle((4.25, 2), 1.5, 3, fc="none", ec=ORANGE, lw=1.2, ls="--"))
    for yy in [2.0, 4.25]:
        ax.add_patch(Rectangle((4.6, yy), 0.8, 0.75, fc=ORANGE, alpha=0.35, ec="none"))
    ax.text(6.0, 5.4, "σ_máx = Kt·V/A_neta (borde del agujero)", fontsize=9.5, color=ORANGE, fontweight="bold")
    arrow(ax, (8.6, 3.5), (5.9, 3.5), c=BLUE, lw=2.4); ax.text(6.4, 3.65, "V_total", color=BLUE, fontsize=10, fontweight="bold")
    ax.add_patch(Wedge((5, 3.5), 0.75, -60, 60, width=0.18, fc=RED, alpha=0.8))
    ax.text(6.0, 2.35, "aplastamiento σ_apl = V/(d·t)", fontsize=9.5, color=RED)
    dim(ax, (4.25, 1.5), (5.75, 1.5), "d = 9", fs=9); dim(ax, (1, 1.0), (9, 1.0), "w (ancho de banda)", fs=9)
    dim(ax, (0.6, 2), (0.6, 5), "t = 12", fs=9, rot=90)
    ax.text(1, 6.6, "A_neta = (w − d)·t = 372 mm²   ·   Kt = 2.3   ·   SAE 1020 (σf = 210 MPa)", fontsize=9.5, color=GRAPH)
    save(fig, "f18_agujero")

# ---------------------------------------------------------------- s19 soldadura
def s19():
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 3.9), gridspec_kw={"width_ratios": [1.1, 1]})
    ax = axs[0]; ax.set_xlim(0, 6); ax.set_ylim(0, 6); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((0.3, 0.6), 5.4, 1.0, fc="#DCE6F0", ec=NAVY))
    ax.text(4.8, 0.95, "Base", fontsize=9, color=NAVY)
    ax.add_patch(Rectangle((1.7, 1.6), 0.45, 4.0, fc=LBLUE, ec=NAVY))
    ax.text(1.0, 4.0, "Tubo\nØ100", fontsize=9, color=NAVY, ha="center")
    ax.add_patch(Polygon([(2.15, 1.6), (3.35, 1.6), (2.15, 2.8)], fc=ORANGE, ec=GRAPH))
    ax.plot([2.15, 2.75], [1.6, 2.2], color=GRAPH, lw=1.2, ls="--")
    ax.text(2.85, 2.35, "a = 0.707h\n= 4.242 mm", fontsize=9.5, color=GRAPH)
    dim(ax, (2.15, 1.35), (3.35, 1.35), "h = 6", fs=9)
    ax.text(0.3, 5.7, "Filete perimetral · E7018", fontsize=9.5, color=ORANGE, fontweight="bold")
    ax = axs[1]; ax.set_xlim(-70, 70); ax.set_ylim(-70, 75); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Circle((0, 0), 54.242, fc=ORANGE, alpha=0.8, ec=GRAPH))
    ax.add_patch(Circle((0, 0), 50, fc="white", ec=NAVY))
    ax.plot([0, 50 * math.cos(2.5)], [0, 50 * math.sin(2.5)], color=NAVY, lw=1.2)
    ax.text(-30, 8, "r_i = 50", fontsize=9, color=NAVY)
    ax.plot([0, 54.242 * math.cos(-0.6)], [0, 54.242 * math.sin(-0.6)], color=ORANGE, lw=1.2)
    ax.text(8, -22, "r_e = 54.242", fontsize=9, color=ORANGE, fontweight="bold")
    ax.text(0, 64, "Sección de garganta (anillo)", ha="center", fontsize=9.5, color=GRAPH)
    ax.text(0, -68, "As = 1389.2 mm² · Jp = 3.78×10⁶ mm⁴ · Jx = Jp/2", ha="center", fontsize=9, color=GRAPH)
    fig.tight_layout(); save(fig, "f19_soldadura")

def s20():
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 3.7), gridspec_kw={"width_ratios": [1.3, 1]})
    ax = axs[0]
    labs = ["τ_t (Mz)", "τ_c (Fh)", "σ_flexión (Mv)", "σ_axial (Fz)", "σ' Von Mises"]
    vals = [3.235, 0.269, 2.112, 0.113, 6.464]
    cols = [BLUE, LBLUE, ORANGE, "#F3B98C", GRAPH]
    ax.barh(labs[::-1], vals[::-1], color=cols[::-1], height=0.6)
    for i, v in enumerate(vals[::-1]): ax.text(v + 0.1, i, f"{v} MPa", va="center", fontsize=9.5, fontweight="bold")
    ax.set_xlim(0, 8.5); ax.set_xlabel("MPa"); ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    ax = axs[1]
    ax.bar(["ZAC\nSAE 1020", "Aporte\nE7018"], [32.49, 61.88], color=[GREEN, GREEN], width=0.55)
    for i, v in enumerate([32.49, 61.88]): ax.text(i, v + 1.5, f"n = {v}", ha="center", fontsize=10.5, fontweight="bold", color=GREEN)
    ax.set_ylim(0, 72); ax.set_ylabel("Factor de seguridad"); ax.axhline(1, color=RED, ls="--", lw=1)
    fig.tight_layout(); save(fig, "f20_soldadura_vm")

# ---------------------------------------------------------------- s21 junta D1/D2
def joint_sec(ax, x0, L, title, cls):
    sc = 0.06
    h = L * sc
    ax.add_patch(Rectangle((x0, 1.0), 3.2, h / 2, fc="#DCE6F0", ec=NAVY))
    ax.add_patch(Rectangle((x0, 1.0 + h / 2), 3.2, h / 2, fc="#C8D8E8", ec=NAVY))
    ax.add_patch(Rectangle((x0 + 1.35, 0.6), 0.5, h + 0.4, fc="#9AA5B1", ec=GRAPH))
    ax.add_patch(Rectangle((x0 + 1.05, 1.0 + h), 1.1, 0.5, fc="#7D8894", ec=GRAPH))
    ax.add_patch(Polygon([(x0 + 1.05, 1.0 + h), (x0 + 0.3, 1.0 + h / 2), (x0 + 0.3, 1.0 + h / 2), (x0 + 2.9, 1.0 + h / 2), (x0 + 2.15, 1.0 + h)], fc=ORANGE, alpha=0.18, ec=ORANGE, ls="--"))
    ax.text(x0 + 1.6, 1.0 + h + 0.9, title, ha="center", fontsize=11, fontweight="bold", color=NAVY)
    ax.text(x0 + 1.6, 1.0 + h + 0.6, cls, ha="center", fontsize=9, color=GRAPH)
    dim(ax, (x0 + 3.45, 1.0), (x0 + 3.45, 1.0 + h), f"L = {L} mm", fs=9, rot=90)
def s21():
    fig, ax = canvas(6.4, 4.0, (0, 9.6), (0, 5.6))
    joint_sec(ax, 0.3, 40, "Junta D1", "ISO 8765 · clase 12.9")
    joint_sec(ax, 5.2, 30, "Junta D2", "DIN 912 · clase 8.8")
    ax.text(0.3, 0.1, "6 × M10×1.5 laminados en frío · R_bc = 75 mm · placas SAE 1045 · cono de compresión (naranja)", fontsize=8.5, color=DG)
    save(fig, "f21_juntas")

# ---------------------------------------------------------------- s22/23 Rötscher
def rotscher(name, D):
    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    for (Pi, r, col, lab) in D:
        kt = 1.0; kp = kt / r
        dT = Pi / kt; dP = Pi / kp
        ax.plot([0, dT], [0, Pi], color=col, lw=2.2)
        ax.plot([dT, dT + dP], [Pi, 0], color=col, lw=2.2, ls="--")
        ax.plot([dT], [Pi], "o", color=col)
        ax.text(dT + 0.6, Pi + 0.8, f"{lab}: Pi = {Pi} kgf", color=col, fontsize=10, fontweight="bold")
    Pi, r = D[0][0], D[0][1]
    W = 33.349; dT = Pi; dx = W / (1 + 1 / r)
    ax.plot([dT, dT + dx], [Pi, Pi + dx], color=NAVY, lw=1.4)
    ax.annotate("", (dT + dx, 43.354), (dT + dx, Pi), arrowprops=dict(arrowstyle="<|-|>", color=ORANGE))
    ax.text(dT + dx + 0.6, 40.5, "W·r/(1+r)", color=ORANGE, fontsize=9.5)
    ax.axhline(43.354, color=RED, lw=1, ls=":"); ax.text(1, 44.3, "P_T = 43.354 kgf", color=RED, fontsize=10)
    ax.set_xlabel("Deformación δ (escala relativa, k_T normalizado)"); ax.set_ylabel("Fuerza [kgf]")
    ax.set_ylim(0, 50); ax.set_xlim(0, 52); ax.grid(color="#EEF1F4")
    ax.text(2, 6, "— tornillo (k_T)\n- - placas (k_P = k_T / r)", fontsize=9.5, color=GRAPH)
    save(fig, name)

def s22():
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 3.8), gridspec_kw={"width_ratios": [1, 1.2]})
    ax = axs[0]; ax.set_xlim(0, 5); ax.set_ylim(0, 6); ax.axis("off")
    def spring(ax, x, y0, y1, col, lab):
        ys = np.linspace(y0, y1, 41); xs = x + 0.3 * np.sign(np.sin(np.linspace(0, 10 * np.pi, 41)))
        xs[:3] = x; xs[-3:] = x; ax.plot(xs, ys, color=col, lw=2); ax.text(x, y0 - 0.45, lab, ha="center", fontsize=10, color=col, fontweight="bold")
    ax.add_patch(Rectangle((0.5, 4.8), 4, 0.25, fc=GRAPH)); ax.add_patch(Rectangle((0.5, 0.9), 4, 0.25, fc=GRAPH))
    spring(ax, 1.5, 1.15, 4.8, BLUE, "K_T"); spring(ax, 3.5, 1.15, 4.8, ORANGE, "K_P")
    arrow(ax, (2.5, 5.05), (2.5, 5.9), c=RED, lw=2.2); ax.text(2.7, 5.4, "W", color=RED, fontweight="bold")
    ax.text(2.5, 0.2, "en paralelo frente a W", ha="center", fontsize=9, color=DG)
    ax = axs[1]
    ax.bar(["D1 (L=40)", "D2 (L=30)"], [0.1714, 0.2067], color=[NAVY, BLUE], width=0.5)
    for i, v in enumerate([0.1714, 0.2067]): ax.text(i, v + 0.006, f"r = {v}", ha="center", fontweight="bold", fontsize=10.5)
    ax.set_ylim(0, 0.26); ax.set_ylabel("r = K_T / K_P")
    ax.text(0.5, 0.235, "fracción al tornillo r/(1+r): 14.6 % · 17.1 %", ha="center", fontsize=9, color=GRAPH)
    fig.tight_layout(); save(fig, "f22_rigidez_junta")

def s24():
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    x = np.arange(2); w = 0.36
    ax.bar(x - w / 2, [132.31, 79.07], w, color=NAVY, label="n_est")
    ax.bar(x + w / 2, [91.63, 55.27], w, color=BLUE, label="n_fat")
    for xi, v in zip(list(x - w / 2) + list(x + w / 2), [132.31, 79.07, 91.63, 55.27]):
        ax.text(xi, v + 2, f"{v}", ha="center", fontsize=10.5, fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels(["D1 · 12.9", "D2 · 8.8"]); ax.set_ylim(0, 150)
    ax.axhline(1, color=RED, lw=1, ls="--"); ax.legend(frameon=False); ax.set_ylabel("Factor de seguridad")
    save(fig, "f24_juntas_fs")

def s25():
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 4.0), gridspec_kw={"width_ratios": [1, 1.25]})
    ax = axs[0]; ax.set_xlim(-1.4, 1.4); ax.set_ylim(-1.5, 1.6); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Circle((0, 0), 1.1, fc="#DCE6F0", ec=NAVY, lw=1.6)); ax.add_patch(Circle((0, 0), 0.35, fc="white", ec=NAVY))
    for k in range(6):
        a = math.radians(60 * k + 30); p = (0.75 * math.cos(a), 0.75 * math.sin(a))
        ax.add_patch(Circle(p, 0.08, fc=GRAPH))
        arrow(ax, p, (p[0] - 0.3 * math.sin(a), p[1] + 0.3 * math.cos(a)), c=GREEN, lw=1.6, ms=9)
    ax.add_patch(Arc((0, 0), 2.6, 2.6, theta1=-40, theta2=40, color=RED, lw=2.4)); arrow(ax, (1.0, 0.8), (0.9, 0.92), c=RED)
    ax.text(0, 1.35, "Mz (demanda)", color=RED, ha="center", fontweight="bold")
    ax.text(0, -1.45, "μ·Pi por tornillo (capacidad)", color=GREEN, ha="center", fontsize=9.5)
    ax = axs[1]
    ax.bar(["Capacidad\nMr = Pi·μ·N·R_bc", "Demanda\nMz frenado"], [2597, 22981.17], color=[GREEN, RED], width=0.55)
    ax.text(0, 2597 + 600, "≈ 2597", ha="center", fontweight="bold", fontsize=11)
    ax.text(1, 22981 + 600, "22 981.17", ha="center", fontweight="bold", fontsize=11)
    ax.set_ylim(0, 27000); ax.set_ylabel("kgf·mm")
    ax.text(0, 9000, "Mr / Mz ≈ 0.113\n(11.3 %)", ha="center", fontsize=12, color=RED, fontweight="bold")
    fig.tight_layout(); save(fig, "f25_friccion")

# ---------------------------------------------------------------- s26 eje A1 rodamientos en O
def s26():
    fig, ax = canvas(6.6, 4.2, (-1, 11), (-2.4, 5.0))
    ax.add_patch(Rectangle((0, -0.3), 9.6, 0.6, fc="#B8C2CC", ec=GRAPH))
    for x, lab in [(1.2, "B"), (5.2, "A")]:
        ax.add_patch(Rectangle((x - 0.45, 0.3), 0.9, 0.7, fc=NAVY)); ax.add_patch(Rectangle((x - 0.45, -1.0), 0.9, 0.7, fc=NAVY))
        ax.plot([x - 0.4, x + 0.4], [0.35, 0.95] if lab == "A" else [0.95, 0.35], color="white", lw=2)
        ax.plot([x - 0.4, x + 0.4], [-0.35, -0.95] if lab == "A" else [-0.95, -0.35], color="white", lw=2)
        ax.text(x, 1.25, lab, ha="center", fontweight="bold", color=NAVY)
    arrow(ax, (5.2, -2.3), (5.2, -1.05), c=BLUE, lw=2.4); ax.text(5.4, -2.2, "R1 = 2773.34 N", color=BLUE, fontweight="bold", fontsize=10)
    arrow(ax, (1.2, 2.3), (1.2, 1.05), c=BLUE, lw=2.4); ax.text(1.4, 2.0, "R2 = 2400.10 N", color=BLUE, fontweight="bold", fontsize=10)
    arrow(ax, (9.6, 2.5), (9.6, 0.35), c=ORANGE, lw=2.6); ax.text(8.2, 2.7, "Fr = Fh = 373.24 N", color=ORANGE, fontweight="bold", fontsize=10)
    moment(ax, (9.6, 0), 0.75, -70, 70, color=RED); ax.text(10.0, -1.3, "Mf = Mv\n73.61 N·m", color=RED, fontsize=9.5, fontweight="bold")
    arrow(ax, (11.0, 0), (9.7, 0), c=GRAPH, lw=2); ax.text(9.9, 0.35, "Ka = Fz", fontsize=9, color=GRAPH)
    dim(ax, (1.2, 3.4), (5.2, 3.4), "Ls = 40 mm", fs=9.5); dim(ax, (5.2, 3.4), (9.6, 3.4), "Lv = 60 mm", fs=9.5)
    ax.text(-0.8, 4.6, "Eje A1 · montaje en «O» (esquemático, no a escala)", fontsize=9.5, color=DG)
    save(fig, "f26_eje_A1")

def bearing_pic(name, kind):
    fig, ax = canvas(4.4, 4.0, (0, 6), (0, 5.4))
    ax.add_patch(Rectangle((0.5, 3.6), 5, 0.8, fc=NAVY)); ax.add_patch(Rectangle((0.5, 1.0), 5, 0.8, fc=NAVY))
    ax.add_patch(Rectangle((0.5, 2.3), 5, 0.8, fc="#B8C2CC", ec=GRAPH)); ax.text(3, 2.7, "eje", ha="center", va="center", fontsize=9)
    for yc, sgn in [(3.35, 1), (2.05, -1)]:
        if kind == "cone":
            ax.add_patch(Polygon([(2.3, yc - 0.25), (3.7, yc - 0.25 + 0.25 * sgn), (3.7, yc + 0.25 + 0.25 * sgn), (2.3, yc + 0.25)], fc=ORANGE, ec=GRAPH))
        else:
            ax.add_patch(Circle((3, yc), 0.28, fc=ORANGE, ec=GRAPH))
            a = math.radians(40)
            ax.plot([3 - 0.9 * math.sin(a) * sgn, 3 + 0.9 * math.sin(a) * sgn], [yc - 0.9 * math.cos(a), yc + 0.9 * math.cos(a)], color=RED, lw=1.4, ls="--")
    ax.text(3, 4.9, "Rodillos cónicos FAG 32007X" if kind == "cone" else "Contacto angular FAG 7204B (α = 40°)", ha="center", fontsize=10, color=NAVY, fontweight="bold")
    if kind != "cone":
        arrow(ax, (0.2, 2.7), (0.45, 2.7), c=GREEN, lw=2); ax.text(0.1, 0.35, "precarga axial Pi = 110 N  → línea de contacto (rojo)", fontsize=8.5, color=GREEN)
    else:
        ax.text(0.5, 0.35, "sin precarga · Fa inducida por conicidad", fontsize=8.5, color=GRAPH)
    save(fig, name)

def s29():
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 3.8), gridspec_kw={"width_ratios": [1.3, 1]})
    ax = axs[0]
    ax.barh(["FAG 7204B", "FAG 32007X"], [38896.29, 4160089], color=[BLUE, NAVY], height=0.5)
    ax.set_xscale("log"); ax.set_xlim(5e3, 3e7); ax.axvline(20000, color=RED, ls="--", lw=1.5)
    ax.text(21000, 1.4, "L10h mín = 20 000 h", color=RED, fontsize=9)
    ax.text(38896 * 1.15, 0, "38 896 h · FS 2.76", va="center", fontsize=9.5, fontweight="bold")
    ax.text(4160089 * 1.15, 1, "4.16×10⁶ h\nFS 21.09", va="center", fontsize=9, fontweight="bold")
    ax.set_xlabel("Vida L10h [h] (log)"); ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    ax = axs[1]; ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.6, 1.7); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Circle((0, 0), 0.35, fc=LBLUE, ec=NAVY)); ax.text(0, 0, "6206", ha="center", va="center", fontsize=8)
    for k in range(3):
        a = math.radians(90 + 120 * k); p = (1.0 * math.cos(a), 1.0 * math.sin(a))
        ax.add_patch(Circle(p, 0.38, fc="#F3D9C4", ec=ORANGE))
        arrow(ax, (0.36 * math.cos(a), 0.36 * math.sin(a)), (0.9 * math.cos(a), 0.9 * math.sin(a)), c=ORANGE, lw=1.8, ms=10)
    ax.text(0, -1.55, "ΣFr = 0 idealizado → P → 0\n(hipótesis pendiente de revisión)", ha="center", fontsize=8.5, color=AMBER, fontweight="bold")
    fig.tight_layout(); save(fig, "f29_rodamientos")

# ---------------------------------------------------------------- planetario
def s30():
    fig, ax = plt.subplots(figsize=(5.2, 5.2)); ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-85, 85); ax.set_ylim(-85, 85)
    ax.add_patch(Circle((0, 0), 74, fc="#E7EDF4", ec=NAVY, lw=1.2)); ax.add_patch(Circle((0, 0), 65, fc="white", ec=NAVY, lw=1.4, ls="--"))
    ax.add_patch(Circle((0, 0), 13, fc=BLUE, alpha=0.85, ec=NAVY)); ax.text(0, 0, "S\nZs=13", ha="center", va="center", fontsize=7.5, color="white", fontweight="bold")
    for k in range(3):
        a = math.radians(90 + 120 * k); c = (39 * math.cos(a), 39 * math.sin(a))
        ax.add_patch(Circle(c, 26, fc="#F3D9C4", ec=ORANGE, lw=1.4)); ax.add_patch(Circle(c, 5, fc=GRAPH))
        ax.text(c[0], c[1] - 13, "P · Zp=26", ha="center", fontsize=7.5, color=GRAPH)
    ax.add_patch(Circle((0, 0), 39, fc="none", ec=GREEN, lw=1.2, ls=":"))
    ax.plot([0, 39 * math.cos(math.radians(90))], [0, 39], color=GREEN, lw=1.2)
    ax.text(-18, 22, "I = 39", color=GREEN, fontsize=9, fontweight="bold")
    ax.text(0, -80, "Corona fija Zc = 65 (Ø130) · m = 2 mm · e = 28 mm", ha="center", fontsize=9, color=NAVY)
    ax.text(-84, 78, "Portaplanetas = salida (círculo verde)", fontsize=8.5, color=GREEN)
    save(fig, "f30_planetario")

def s31():
    fig, ax = canvas(6.6, 3.8, (0, 14), (0, 8))
    box(ax, 0.3, 3.0, 3.2, 2.0, "Motor A1\n→ Solar\n37.57 N·m", fc=BLUE, ec=BLUE, tc="white", fs=11, bold=True)
    box(ax, 5.4, 3.0, 3.2, 2.0, "3 planetas\n(Np = 3)", fc="#F3D9C4", ec=ORANGE, tc=GRAPH, fs=11, bold=True)
    box(ax, 10.5, 4.6, 3.2, 2.0, "Portaplanetas\n(salida A1)\n225.45 N·m", fc=GREEN, ec=GREEN, tc="white", fs=10.5, bold=True)
    box(ax, 10.5, 0.8, 3.2, 2.0, "Corona fija\n(reacción)\n187.87 N·m", fc=GRAPH, ec=GRAPH, tc="white", fs=10.5, bold=True)
    arrow(ax, (3.5, 4.0), (5.4, 4.0), c=GRAPH); arrow(ax, (8.6, 4.4), (10.5, 5.5), c=GREEN); arrow(ax, (8.6, 3.6), (10.5, 1.9), c=GRAPH, ls="--")
    ax.text(0.3, 7.3, "i_t = ω_porta/ω_solar = 1/6  →  reducción 6:1", fontsize=11, color=NAVY, fontweight="bold")
    ax.text(0.3, 0.3, "Balance: 37.57 + 187.87 ≈ 225.45 N·m", fontsize=10, color=GRAPH)
    save(fig, "f31_flujo_planetario")

def s32():
    fig, ax = canvas(5.4, 4.8, (-4, 4), (-3.4, 3.8))
    ax.add_patch(Circle((0, 0), 2.2, fc="#F3D9C4", ec=ORANGE, lw=1.6)); ax.add_patch(Circle((0, 0), 0.5, fc=GRAPH))
    ax.text(0, -0.95, "perno + INA NA 6902", ha="center", fontsize=9, color=GRAPH)
    arrow(ax, (-2.2, -1.2), (-2.2, 1.0), c=ORANGE, lw=2.6); ax.text(-3.9, -1.7, "f1 = 963.44 N\n(engrane solar)", color=ORANGE, fontsize=9.5, fontweight="bold")
    arrow(ax, (2.2, -1.2), (2.2, 1.0), c=ORANGE, lw=2.6); ax.text(2.35, -1.7, "f1 = 963.44 N\n(engrane corona)", color=ORANGE, fontsize=9.5, fontweight="bold")
    arrow(ax, (0, 0.5), (0, -2.6), c=RED, lw=3); ax.text(0.2, -3.2, "f3 = 2·f1 = 1926.88 N (sobre el perno)", color=RED, fontsize=10, fontweight="bold")
    arrow(ax, (-3.6, 0.3), (-2.3, 0.3), c=BLUE, lw=2); ax.text(-3.9, 0.55, "Fr1 = 350.66 N", color=BLUE, fontsize=9.5, fontweight="bold")
    ax.text(-3.9, 3.3, "DCL de un planeta", fontsize=11, color=NAVY, fontweight="bold")
    save(fig, "f32_planeta_dcl")

def chain(name, items, notes):
    fig, ax = canvas(6.6, 2.6, (0, 16), (0, 5.4))
    n = len(items); w = 3.4; gap = (16 - n * w) / (n - 1) if n > 1 else 0
    for i, (t, fc) in enumerate(items):
        x = i * (w + gap)
        box(ax, x, 1.6, w, 2.4, t, fc=fc, ec=fc, tc="white", fs=10.5, bold=True)
        if i < n - 1:
            arrow(ax, (x + w, 2.8), (x + w + gap, 2.8), c=GRAPH, lw=2)
            ax.text(x + w + gap / 2, 3.3, notes[i], ha="center", fontsize=9.5, color=ORANGE, fontweight="bold")
    save(fig, name)

def s34():
    fig, ax = canvas(6.6, 3.9, (-2.2, 12.2), (-4.6, 4.4))
    r1, r2, d = 1.4, 2.8, 8.5
    ax.add_patch(Circle((0, 0), r1, fc="#DCE6F0", ec=NAVY, lw=1.6)); ax.add_patch(Circle((d, 0), r2, fc="#DCE6F0", ec=NAVY, lw=1.6))
    a = math.asin((r2 - r1) / d)
    for s in [1, -1]:
        p1 = (-r1 * math.sin(a), s * r1 * math.cos(a)); p2 = (d - r2 * math.sin(a), s * r2 * math.cos(a))
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=ORANGE, lw=3)
    ax.add_patch(Arc((0, 0), 2 * r1, 2 * r1, theta1=90 + math.degrees(a), theta2=270 - math.degrees(a), color=ORANGE, lw=3))
    ax.add_patch(Arc((d, 0), 2 * r2, 2 * r2, theta1=-90 + math.degrees(a) * -1, theta2=90 + math.degrees(a) * -1, color=ORANGE, lw=3))
    ax.add_patch(Circle((0, 0), 0.25, fc=GRAPH)); ax.add_patch(Circle((d, 0), 0.3, fc=GRAPH))
    ax.text(0, -r1 - 0.8, "Motriz (motor)\nZm = 15 · Ø45.48", ha="center", fontsize=9.5, color=NAVY)
    ax.text(d, -r2 - 0.9, "Conducida (eje A2)\nZe = 30 · Ø90.96", ha="center", fontsize=9.5, color=NAVY)
    ax.text(-1.8, 3.9, "Correa síncrona Paso L · p = 9.525 mm · B = 25.4 mm", fontsize=9.5, color=ORANGE, fontweight="bold")
    ax.text(4.2, -3.6, "i = Zm/Ze = 15/30 = 0.50", fontsize=11, color=GRAPH, fontweight="bold", ha="center")
    save(fig, "f34_correa")

def s35():
    fig, ax = canvas(6.4, 4.0, (-1.4, 10), (-2.6, 4.6))
    s = 0.028
    ax.add_patch(FancyBboxPatch((0, -0.3), 275 * s, 0.6, boxstyle="round,pad=0,rounding_size=0.3", fc="#EEF1F5", ec=BLUE, lw=1.8))
    joint(ax, 0, 0, 0.35, label="A2", lo=(-0.4, 0.5)); cm_symbol(ax, 137.5 * s, 0)
    ax.add_patch(Circle((275 * s, 0), 0.4, fc=ORANGE, ec=GRAPH, zorder=8)); ax.text(275 * s - 0.4, 0.6, "mp = 5 kg", fontsize=9.5, color=ORANGE, fontweight="bold")
    ax.text(137.5 * s - 1.2, 0.6, "m2 = 3.1625 kg", fontsize=9.5, color=BLUE)
    dim(ax, (0, -0.9), (275 * s, -0.9), "L2 = 275 mm", fs=9.5)
    moment(ax, (0, 0), 1.0, 100, 260, color=RED); ax.text(-1.3, -2.3, "M_A2 = I_A2·α_f = 22.774 N·m", fontsize=10, color=RED, fontweight="bold")
    ax.add_patch(Circle((0, 0), 1.27, fc="none", ec=ORANGE, lw=1.2, ls="--"))
    arrow(ax, (0, 1.27), (1.8, 1.27), c=ORANGE, lw=2.4); ax.text(0.2, 1.55, "Ft = 500.77 N (en R = 45.48 mm)", fontsize=9.5, color=ORANGE, fontweight="bold")
    ax.text(2.6, 3.6, "I_A2 = ⅓m2L2² + mpL2² = 0.0797 + 0.3781", fontsize=10, color=GRAPH)
    save(fig, "f35_A2")

def s37():
    fig, axs = plt.subplots(1, 3, figsize=(6.8, 3.3))
    data = [("Par motor [N·m]", [37.57, 11.39]), ("Velocidad motor [rpm]", [290, 105]), ("Potencia ideal [W]", [1141.08, 125.21])]
    for ax, (t, v) in zip(axs, data):
        ax.bar(["A1", "A2"], v, color=[NAVY, BLUE], width=0.55); ax.set_title(t, fontsize=10, color=GRAPH)
        for i, x in enumerate(v): ax.text(i, x * 1.02, f"{x:g}", ha="center", fontsize=10, fontweight="bold")
        ax.set_ylim(0, max(v) * 1.25)
    fig.tight_layout(); save(fig, "f37_motores")

def s38():
    fig, ax = canvas(5.0, 5.2, (0, 8), (0, 8.4))
    ax.add_patch(Rectangle((0.4, 6.0), 7.2, 1.2, fc="#EEF1F5", ec=BLUE, lw=1.6)); ax.text(0.6, 7.35, "Eslabón 2 (aloja motores A3/A4)", fontsize=9.5, color=BLUE)
    for x, t in [(1.0, "M A3"), (5.6, "M A4")]:
        ax.add_patch(Rectangle((x, 6.15), 1.4, 0.9, fc=NAVY)); ax.text(x + 0.7, 6.6, t, color="white", ha="center", va="center", fontsize=9, fontweight="bold")
    ax.add_patch(Rectangle((3.75, 0.9), 0.5, 7.0, fc="#B8C2CC", ec=GRAPH))
    for yy in np.arange(1.0, 5.6, 0.25): ax.plot([3.75, 4.25], [yy, yy + 0.12], color=GRAPH, lw=0.6)
    ax.add_patch(Rectangle((3.92, 0.9), 0.16, 7.0, fc="white", ec=GRAPH, lw=0.5)); ax.text(4.45, 3.0, "vástago hueco\n(línea neumática)", fontsize=8.5, color=GREEN)
    ax.add_patch(Rectangle((3.2, 5.0), 1.6, 0.45, fc=ORANGE)); ax.text(2.3, 5.1, "tuerca\nhusillo", fontsize=8, color=ORANGE, ha="center")
    ax.add_patch(Rectangle((3.2, 4.35), 1.6, 0.45, fc=GREEN)); ax.text(2.3, 4.35, "tuerca\nestriada", fontsize=8, color=GREEN, ha="center")
    ax.plot([2.4, 3.2], [6.6, 5.25], color=ORANGE, lw=2); ax.plot([5.6, 4.8], [6.6, 4.6], color=GREEN, lw=2)
    ax.add_patch(Rectangle((3.3, 0.3), 1.4, 0.6, fc="#F3B98C", ec=GRAPH)); ax.text(4.0, 0.05, "gripper", fontsize=8.5, ha="center")
    ax.text(5.0, 1.8, "BSSP Overlap\n(husillo de bolas +\nguía estriada)", fontsize=9, color=NAVY, fontweight="bold")
    save(fig, "f38_actuadorZ")

def s39():
    fig, ax = canvas(6.6, 3.8, (0, 16), (0, 9))
    for y, cc, items in [(5.4, ORANGE, ["Motor A3", "Correa", "Tuerca del\nhusillo de bolas", "Traslación Z\n(A3)"]),
                         (1.2, GREEN, ["Motor A4", "Correa", "Tuerca de la\nguía estriada", "Rotación θ\n(A4)"])]:
        for i, t in enumerate(items):
            box(ax, 0.2 + i * 4.0, y, 3.3, 2.0, t, fc=cc if i in (0, 3) else LG, ec=cc, tc="white" if i in (0, 3) else GRAPH, fs=10.5, bold=True)
            if i < 3: arrow(ax, (3.5 + i * 4.0, y + 1.0), (4.2 + i * 4.0, y + 1.0), c=cc)
    ax.text(0.2, 8.4, "Girar sólo la tuerca del husillo → Z  ·  girar ambas tuercas sincronizadas → rotación pura", fontsize=9.5, color=GRAPH)
    save(fig, "f39_desacople")

def s40():
    fig, ax = canvas(6.6, 3.8, (-1.0, 9.4), (-2.8, 3.4))
    s = 0.01
    ax.add_patch(Rectangle((-0.8, -2.4), 1.0, 2.6, fc=LBLUE, ec=NAVY))
    ax.plot([0, 4.75], [0, 0], color=NAVY, lw=9, solid_capstyle="round"); ax.plot([4.75, 7.5], [0, 0], color=BLUE, lw=7, solid_capstyle="round")
    ax.add_patch(Circle((0, 0), 0.22, fc="white", ec=NAVY, lw=2, zorder=6)); ax.text(-0.5, 0.45, "A1", color=NAVY, fontweight="bold")
    ax.add_patch(Circle((4.75, 0), 0.2, fc="white", ec=NAVY, lw=2, zorder=6)); ax.text(4.55, 0.45, "c (codo)", color=NAVY, fontweight="bold")
    ax.add_patch(Circle((7.5, 0), 0.25, fc=ORANGE, zorder=6)); ax.text(7.3, 0.45, "g (punta)", color=ORANGE, fontweight="bold")
    arrow(ax, (7.5, -0.3), (7.5, -1.9), c=RED, lw=2.4); ax.text(7.65, -1.6, "m·(g + a_z)\na_z = 4.0 m/s²", fontsize=9, color=RED)
    arrow(ax, (7.5, 0.3), (8.8, 1.5), c=ORANGE, lw=2.4); ax.text(7.0, 2.2, "inercial por α_f", fontsize=9, color=ORANGE)
    dim(ax, (0, -2.6), (7.5, -2.6), "R_máx = 750 mm · θ2 = 0° (extendido)", fs=9.5)
    ax.text(0.5, 1.5, "Árboles SAE 4140 · eslabones de aluminio", fontsize=9.5, color=GRAPH)
    save(fig, "f40_rigidez")

def s41():
    hbar("f41_torsion", ["θ1 árbol A1", "θ2 árbol A2", "θ2 correa", "θ2 total"], [0.1659, 0.0563, 0.4968, 0.5531],
         [NAVY, BLUE, ORANGE, GRAPH], unit="°", xlabel="Giro [°]", w=6.4, h=3.0)

def s42():
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 3.6), gridspec_kw={"width_ratios": [1.1, 1]})
    ax = axs[0]; ax.set_xlim(-0.5, 8.5); ax.set_ylim(-3, 1.5); ax.axis("off")
    x = np.linspace(0, 7.5, 50)
    ax.plot([0, 7.5], [0, 0], color=MG, lw=6, solid_capstyle="round")
    ax.plot(x, -(x / 7.5) ** 2 * 2.2, color=ORANGE, lw=3); ax.text(0, 0.5, "original", color=DG, fontsize=9)
    ax.text(3.0, -2.4, "deformada (escala exagerada)", color=ORANGE, fontsize=9)
    ax.plot([4.75], [-(4.75 / 7.5) ** 2 * 2.2], "o", color=NAVY); ax.text(4.0, -0.4, "c", color=NAVY, fontweight="bold")
    ax.plot([7.5], [-2.2], "o", color=RED); ax.text(7.7, -2.2, "g", color=RED, fontweight="bold")
    ax = axs[1]
    lab = ["δZ", "δXY", "δ total"]; c = [0.5414, 1.3922, 1.4938]; g = [1.0257, 4.8623, 4.9693]
    xx = np.arange(3); w = 0.36
    ax.bar(xx - w / 2, c, w, color=NAVY, label="codo c"); ax.bar(xx + w / 2, g, w, color=ORANGE, label="punta g")
    for xi, v in zip(list(xx - w / 2) + list(xx + w / 2), c + g): ax.text(xi, v + 0.08, f"{v}", ha="center", fontsize=8.5, fontweight="bold")
    ax.set_xticks(xx); ax.set_xticklabels(lab); ax.set_ylabel("mm"); ax.legend(frameon=False, fontsize=9); ax.set_ylim(0, 5.8)
    fig.tight_layout(); save(fig, "f42_flechas")

def s43():
    hbar("f43_diagnostico", ["Correa A2", "Árbol A1", "Correa + árbol A1", "Eslabones (XY)"], [49.0, 44.6, 93.6, 0.75],
         [ORANGE, NAVY, RED, GREEN], unit="%", xlabel="Contribución a la deformación [%] (valores reportados)", w=6.4, h=3.0, xlim=(0, 115), fmt="{:g}")

def s44():
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 3.4))
    ax = axs[0]
    ax.bar(["Actual\nPaso L", "Objetivo\nHTD 5M/GT2-5M"], [0.4968, 0.18], color=[ORANGE, GREEN], width=0.55)
    ax.text(0, 0.51, "0.4968°", ha="center", fontweight="bold"); ax.text(1, 0.19, "< 0.18°", ha="center", fontweight="bold", color=GREEN)
    ax.set_title("Optimización 1 · θ2 correa", fontsize=10, color=GRAPH); ax.set_ylim(0, 0.6); ax.set_ylabel("°")
    ax = axs[1]
    ax.bar(["Ø35 mm", "Ø45 mm"], [1, 2.73], color=[NAVY, GREEN], width=0.55)
    ax.text(0, 1.05, "×1", ha="center", fontweight="bold"); ax.text(1, 2.8, "×2.73", ha="center", fontweight="bold", color=GREEN)
    ax.set_title("Optimización 2 · rigidez torsional árbol A1", fontsize=10, color=GRAPH); ax.set_ylim(0, 3.3)
    fig.tight_layout(); save(fig, "f44_optim")

def s45():
    fig, ax = plt.subplots(figsize=(6.6, 3.7))
    lab = ["f_n,Z\ninicial", "f_n,Z\nestructural pura", "f_n,XY\ninicial", "f_n,XY\nA1 Ø45"]
    v = [17.53, 28.4, 20.86, 34.47]; col = [RED, AMBER, RED, GREEN]
    ax.axhspan(25, 30, color=AMBER, alpha=0.18); ax.text(-0.45, 31.2, "Criterio de cátedra 25–30 Hz", fontsize=9.5, color="#8A6A10")
    ax.bar(lab, v, color=col, width=0.55, zorder=3)
    for i, x in enumerate(v): ax.text(i, x + 0.8, f"{x} Hz", ha="center", fontweight="bold", fontsize=10.5)
    ax.set_ylim(0, 40); ax.set_ylabel("Frecuencia natural [Hz]"); ax.grid(axis="y", color="#EEF1F4", zorder=0)
    save(fig, "f45_modal")

def s46():
    fig, ax = canvas(12.2, 2.6, (0, 24.4), (0, 5))
    steps = ["1 · Modelo\nCAD", "2 · Materiales\nSAE 4140 · Al", "3 · Condiciones\nde borde", "4 · Cargas\nMz Mv Fh Fz a_z", "5 · Mallado", "6 · Análisis\nestático", "7 · Análisis\nmodal", "8 · Contraste\nanalítico-FEM"]
    for i, t in enumerate(steps):
        x = 0.2 + i * 3.05
        box(ax, x, 1.2, 2.6, 2.4, t, fc="#7A8794" if i < 7 else AMBER, ec="none", tc="white", fs=10, bold=True)
        if i < 7: arrow(ax, (x + 2.6, 2.4), (x + 3.05, 2.4), c=GRAPH, lw=1.6, ms=10)
    save(fig, "f46_fem")

def s47():
    fig, ax = canvas(4.8, 4.8, (-3.2, 4.2), (-0.8, 6.4))
    ax.add_patch(Rectangle((-1.75, 0), 3.5, 2.55, fc="#B8C2CC", ec=GRAPH, lw=1.6))
    ax.add_patch(Ellipse((0, 2.55), 3.5, 0.7, fc="#D5DCE3", ec=GRAPH, lw=1.4)); ax.add_patch(Ellipse((0, 0), 3.5, 0.7, fc="none", ec=GRAPH, lw=1.0, ls="--"))
    dim(ax, (-1.75, -0.6), (1.75, -0.6), "Ø87.5 mm", fs=10)
    dim(ax, (2.2, 0), (2.2, 2.55), "h = 63.72", fs=10, rot=90)
    ax.plot([-2.2, 2.0], [2.55 - 0.85, 2.55 - 0.85], color=ORANGE, lw=1.6, ls="--")
    ax.text(-3.15, 2.05, "zona de\nagarre h/3\n= 21.24 mm", fontsize=9, color=ORANGE, fontweight="bold")
    arrow(ax, (-2.9, 1.25), (-1.8, 1.25), c=BLUE, lw=2.2); arrow(ax, (2.9, 1.25), (1.8, 1.25), c=BLUE, lw=2.2) if False else None
    ax.text(-1.6, 4.0, "Acero · ρ = 7.83 g/cm³\nm = 3.0 kg", fontsize=10.5, color=NAVY, fontweight="bold")
    save(fig, "f47_pieza")

def s49():
    fig, axs = plt.subplots(1, 2, figsize=(6.8, 3.6), gridspec_kw={"width_ratios": [1.2, 1]})
    ax = axs[0]; ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off")
    box(ax, 0.2, 2.6, 2.0, 1.4, "Red\n6.0 bar", fc=BLUE, ec=BLUE, tc="white", fs=10, bold=True)
    box(ax, 3.0, 2.6, 2.2, 1.4, "Válvula\n3/2 NC", fc=LG, ec=GRAPH, tc=GRAPH, fs=10)
    box(ax, 6.0, 2.2, 3.6, 2.2, "FESTO\nAEVUZ-50-25-A-P-A\nsimple efecto\na tracción", fc=NAVY, ec=NAVY, tc="white", fs=9, bold=True)
    arrow(ax, (2.2, 3.3), (3.0, 3.3), c=GRAPH); arrow(ax, (5.2, 3.3), (6.0, 3.3), c=GRAPH)
    ax.text(6.0, 5.0, "presión → abre\nsin presión → resorte cierra", fontsize=9, color=GREEN, fontweight="bold")
    ax.text(0.2, 1.2, "A_ef = 1850.40 mm² · ηc = 0.85\nF_apertura ≈ 600 N", fontsize=9.5, color=GRAPH)
    ax = axs[1]
    ax.bar(["p requerida", "p de línea"], [3.82, 6.0], color=[ORANGE, GREEN], width=0.55)
    for i, x in enumerate([3.82, 6.0]): ax.text(i, x + 0.15, f"{x} bar", ha="center", fontweight="bold")
    ax.set_ylim(0, 7.5); ax.set_title("FS_p = 6.0 / 3.82 = 1.57", fontsize=10.5, color=GREEN, fontweight="bold")
    fig.tight_layout(); save(fig, "f49_neumatica")

def s48():
    fig, axs = plt.subplots(1, 2, figsize=(5.0, 4.4))
    for ax, closed in zip(axs, [False, True]):
        ax.set_xlim(-2.2, 2.2); ax.set_ylim(-0.6, 6.9); ax.set_aspect("equal"); ax.axis("off")
        dy = 0 if closed else 0.6; open_ = 0 if closed else 0.35
        ax.add_patch(Polygon([(-0.55, 3.8 + dy), (0.55, 3.8 + dy), (0.25, 2.4 + dy), (-0.25, 2.4 + dy)], fc=BLUE, ec=NAVY))
        ax.add_patch(Rectangle((-0.1, 3.8 + dy), 0.2, 1.6, fc="#8A96A3"))
        ys = np.linspace(4.0 + dy, 5.9, 25); xs = 0.45 * np.sign(np.sin(np.linspace(0, 8 * np.pi, 25)))
        ax.plot(xs, ys, color=GREEN, lw=1.8)
        for s in [1, -1]:
            px = s * (1.3 + open_)
            ax.add_patch(Polygon([(s * 0.6 + s * open_ * 0.5, 3.6), (px, 3.6), (px + s * 0.2, 0.6), (px - s * 0.5, 0.6)], fc="#C9D1DB", ec=GRAPH))
            ax.add_patch(Circle((s * 1.0 + s * open_ * 0.6, 3.75), 0.12, fc=GRAPH))
        if closed:
            ax.add_patch(Rectangle((-1.0, 0.3), 2.0, 1.6, fc="#B8C2CC", ec=GRAPH, alpha=0.8))
            arrow(ax, (0, 5.8), (0, 4.6), c=GREEN, lw=2.2)
            ax.text(0, 6.2, "SIN presión\nBLOQUEADO", ha="center", fontsize=9.5, color=GREEN, fontweight="bold")
        else:
            arrow(ax, (0, 4.0), (0, 5.2), c=BLUE, lw=2.2)
            ax.text(0, 6.2, "CON presión\nABIERTO", ha="center", fontsize=9.5, color=BLUE, fontweight="bold")
        ax.text(0, -0.45, "β = 10°–12°", ha="center", fontsize=11, color=ORANGE, fontweight="bold")
    fig.tight_layout(); save(fig, "f48_failsafe")


def s04():
    fig, ax = canvas(12.4, 6.0, (0, 31), (0, 15.6))
    cols = [NAVY, BLUE, "#2F8F9D", "#6A5ACD", "#8E6C3A", "#B5523B", GREEN]
    W_, H_ = 4.4, 1.7
    nodes = {
        "G1a": (0.3, 10.8, "1.1 Parámetros\ny geometría", 0), "G1b": (0.3, 6.2, "1.2 Cinemática\ny pose crítica", 0),
        "G1c": (6.4, 8.5, "1.3 Dinámica · Steiner\ncargas en base", 0),
        "G2a": (15.0, 12.1, "2.1 Bulones M8 y brida", 1), "G2b": (15.0, 9.9, "2.2 Soldadura columna-base", 1),
        "G3": (15.0, 7.7, "3. Juntas precargadas D1/D2", 2), "G4": (15.0, 5.5, "4. Rodamientos A1 + 6206", 3),
        "G5a": (15.0, 3.3, "5.1 Planetario 6:1 + motor A1", 4), "G5b": (7.0, 1.0, "5.2 Correa 2:1 + motor A2", 4),
        "G6": (23.6, 3.3, "6. Actuador Z ·\nrigidez · modal", 5), "G7": (26.4, 9.9, "7. Gripper\nfail-safe", 6),
        "VER": (26.4, 0.4, "Matriz final de\nverificación", 0),
    }
    wide = {"G2a", "G2b", "G3", "G4", "G5a", "G5b"}
    def wd(k): return 6.6 if k in wide else (5.6 if k == "G1c" else W_)
    for k, (x, y, t, ci) in nodes.items():
        box(ax, x, y, wd(k), H_, t, fc=cols[ci], ec=cols[ci], tc="white", fs=9.5, bold=True)
    def c(k, side):
        x, y = nodes[k][0], nodes[k][1]; w = wd(k)
        return {"r": (x + w, y + H_ / 2), "l": (x, y + H_ / 2), "t": (x + w / 2, y + H_), "b": (x + w / 2, y)}[side]
    def link(a, sa, b, sb, lab=None, col=DG, rad=0.0, lp=0.5, dy=0.15):
        p, q = c(a, sa), c(b, sb)
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=12, color=col, lw=1.3,
                                     connectionstyle=f"arc3,rad={rad}", zorder=2))
        if lab:
            m = (p[0] + (q[0] - p[0]) * lp, p[1] + (q[1] - p[1]) * lp + dy)
            ax.text(m[0], m[1], lab, fontsize=9, color=ORANGE, ha="center", va="bottom", fontweight="bold",
                    bbox=dict(fc="white", ec="none", pad=0.4), zorder=4)
    link("G1a", "b", "G1b", "t", "L1, L2, m1, m2")
    link("G1a", "r", "G1c", "l", "m1, m2, mp", lp=0.45)
    link("G1b", "r", "G1c", "l", "d2, dp, α_f", lp=0.45)
    for k, lab in [("G2a", "Mz · Mv · Fh"), ("G2b", "Mz · Mv · Fh · Fz"), ("G3", "Mv · Mz"), ("G4", "Fh · Fz · Mv"), ("G5a", "Mz")]:
        link("G1c", "r", k, "l", lab, lp=0.62)
    link("G1b", "b", "G5b", "l", "ω2 · α_f", rad=0.3, lp=0.3)
    link("G5b", "r", "G6", "b", "rigidez correa", rad=0.25, lp=0.55, dy=-0.9)
    link("G5a", "r", "G6", "l", "árbol A1")
    link("G6", "t", "G7", "b", "masa Z + gripper", lp=0.5)
    link("G1a", "t", "G7", "t", "m_pieza = 3 kg", rad=-0.16, lp=0.5, dy=2.9)
    link("G6", "r", "VER", "t", col=GREEN, rad=-0.2)
    ax.text(0.3, 0.1, "Flechas = magnitudes transferidas entre etapas", fontsize=9, color=DG)
    save(fig, "f04_mapa")

def rotscher(name, D=None):
    fig, ax = plt.subplots(figsize=(6.2, 4.3))
    Pi, r, W = 38.475, 0.1714, 33.349
    kt = 1.0; kp = kt / r
    dT = Pi / kt; dP = Pi / kp
    ax.plot([0, dT], [0, Pi], color=BLUE, lw=2.4, label="Tornillo (K_T)")
    ax.plot([dT, dT + dP], [Pi, 0], color=ORANGE, lw=2.4, label="Placas (K_P = K_T / r)")
    dx = W * r / (1 + r) / kt
    ax.plot([dT, dT + dx], [Pi, Pi + kt * dx], color=BLUE, lw=2.4, ls=":")
    ax.plot([dT + dx, dT + dx + (Pi - W / (1 + r)) / kp], [Pi - W / (1 + r), 0], color=ORANGE, lw=1.4, ls=":")
    x = dT + dx
    ax.annotate("", (x, Pi + kt * dx), (x, Pi - W / (1 + r)), arrowprops=dict(arrowstyle="<|-|>", color=RED, lw=1.8))
    ax.text(x + 0.5, 20, "W = 33.349 kgf", color=RED, fontsize=10, fontweight="bold")
    ax.plot([dT], [Pi], "o", color=NAVY); ax.text(dT - 13, Pi + 2.2, "Pi = 38.475 kgf", color=NAVY, fontsize=10, fontweight="bold")
    ax.axhline(43.354, color=GRAPH, lw=0.8, ls="--"); ax.text(1, 44.4, "P_T = Pi + W·r/(1+r) = 43.354 kgf", color=GRAPH, fontsize=10)
    ax.set_xlabel("Alargamiento / acortamiento δ (escala relativa)"); ax.set_ylabel("Fuerza [kgf]")
    ax.set_ylim(0, 50); ax.set_xlim(0, 52); ax.grid(color="#EEF1F4"); ax.legend(frameon=False, loc="lower right", fontsize=9.5)
    ax.set_title("Diagrama de Rötscher · junta D1 (r = 0.1714)", fontsize=10.5, color=NAVY)
    save(fig, name)

if __name__ == "__main__":
    cover(); s02(); s03(); s04(); s05(); s06(); s07(); pose("f08_cinematica_xy", False); pose("f09_pose_critica", True)
    s10(); s11(); s12(); s13(); s14(); bolts("f15_patron", False); bolts("f16_fuerzas_bulones", True); s17(); s18(); s19(); s20()
    s21(); s22(); rotscher("f23_rotscher", [(38.475, 0.1714, NAVY, "D1"), (37.641, 0.2067, BLUE, "D2")]); s24(); s25()
    s26(); bearing_pic("f27_conico", "cone"); bearing_pic("f28_angular", "ang"); s29(); s30(); s31(); s32()
    chain("f33_motorA1", [("Motor A1\n37.57 N·m\n290 rpm", BLUE), ("Planetario\n6:1", ORANGE), ("Articulación A1\n225.45 N·m\n48.33 rpm", GREEN)], ["×6 rpm", "i_t = 1/6"])
    s34(); s35()
    chain("f36_motorA2", [("Motor A2\n11.39 N·m\n105 rpm", BLUE), ("Correa Paso L\n2:1", ORANGE), ("Articulación A2\n22.774 N·m\n52.50 rpm*", GREEN)], ["Zm = 15", "Ze = 30"])
    s37(); s38(); s39(); s40(); s41(); s42(); s43(); s44(); s45(); s46(); s47(); s48(); s49()
    print("figs ok", len(os.listdir(OUT)))
