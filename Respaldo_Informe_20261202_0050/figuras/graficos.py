# -*- coding: utf-8 -*-
"""Todos los esquemas del informe. Los valores salen de calculo/resultados.json."""
import json, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
matplotlib.rcParams['axes.formatter.use_locale'] = False
from matplotlib.ticker import FuncFormatter
from matplotlib.patches import Circle, Rectangle, Polygon, FancyArrowPatch
H = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(os.path.join(H, '..', 'calculo', 'resultados.json')))
b = V['base']
plt.rcParams.update({'font.family': 'STIXGeneral', 'mathtext.fontset': 'stix', 'font.size': 11})
AZ, RO, VE, NA, VI, GR = '#1f5fa8', '#c0281c', '#1b7f3b', '#d9730d', '#6b2fa0', '#555555'


def n(x, d=2):
    return f'{x:.{d}f}'.replace('.', '{,}')


def fig(w, h, **k):
    f, ax = plt.subplots(figsize=(w, h), **k)
    for a in np.atleast_1d(ax).flat:
        a.set_aspect('equal')
        a.axis('off')
    return f, ax


def flecha(ax, p, q, c, t='', off=(0, 0), lw=2, fs=11, ms=14, ha='center'):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=ms, lw=lw, color=c, shrinkA=0, shrinkB=0, zorder=6))
    if t:
        ax.text(q[0] + off[0], q[1] + off[1], t, color=c, ha=ha, va='center', fontsize=fs, zorder=7, bbox=dict(fc='white', ec='none', alpha=.75, pad=.6))


def momento(ax, c, r, col, t, off, horario=True, a0=150, a1=20, ha='center', fs=11, ry=None):
    """Arco con flecha. horario=True recorre el angulo en sentido decreciente (agujas del reloj)."""
    th = np.radians(np.linspace(a0, a1, 60) if horario else np.linspace(a1, a0, 60))
    x, y = c[0] + r * np.cos(th), c[1] + (ry or r) * np.sin(th)
    ax.plot(x, y, color=col, lw=2.2, zorder=6)
    ax.add_patch(FancyArrowPatch((x[-4], y[-4]), (x[-1] + (x[-1] - x[-3]) * .4, y[-1] + (y[-1] - y[-3]) * .4), arrowstyle='-|>', mutation_scale=16, color=col, lw=2.2, shrinkA=0, shrinkB=0, zorder=6))
    if t:
        ax.text(c[0] + off[0], c[1] + off[1], t, color=col, ha=ha, va='center', fontsize=fs, zorder=7, bbox=dict(fc='white', ec='none', alpha=.75, pad=.6))


def cota(ax, p, q, t, d=0, c=GR, fs=10, rot=None, side=1):
    p, q = np.array(p, float), np.array(q, float)
    u = (q - p) / np.hypot(*(q - p))
    nn = np.array([-u[1], u[0]]) * d
    a, e = p + nn, q + nn
    for s, z in ((p, a), (q, e)):
        ax.plot([s[0], z[0]], [s[1], z[1]], color=c, lw=.6, zorder=3)
    ax.add_patch(FancyArrowPatch(tuple(a), tuple(e), arrowstyle='<|-|>', mutation_scale=8, lw=.8, color=c, shrinkA=0, shrinkB=0, zorder=4))
    ang = np.degrees(np.arctan2(u[1], u[0])) if rot is None else rot
    if ang > 90.1 or ang <= -90:
        ang += 180
    ax.text(*((a + e) / 2), t, color='black', fontsize=fs, ha='center', va='center', rotation=ang, zorder=7, bbox=dict(fc='white', ec='none', pad=.8))


def fin(f, nom):
    f.savefig(os.path.join(H, nom + '.pdf'), bbox_inches='tight', pad_inches=.05)
    f.savefig(os.path.join(H, nom + '.png'), bbox_inches='tight', pad_inches=.05, dpi=110)
    plt.close(f)


G1, G2, P, C2 = [(b[k + 'x'], b[k + 'y']) for k in ('G1', 'G2', 'P', 'P2')]

# ---- 1.1 cinematica
f, ax = fig(5.2, 6.6)
ax.plot([0, C2[0]], [0, C2[1]], color=AZ, lw=7, solid_capstyle='round', alpha=.8)
ax.plot([C2[0], P[0]], [C2[1], P[1]], color='#4da3d9', lw=6, solid_capstyle='round', alpha=.9)
for p, t, o in (((0, 0), '$O\\equiv A_1$', (-62, -2)), (C2, '$A_2$', (-30, 14)), (G1, '$G_1$', (-30, 4)), (G2, '$G_2$', (34, 4)), (P, '$P$ (eje Z + gripper + carga)', (128, 18))):
    ax.add_patch(Circle(p, 8, fc='white', ec='black', lw=1.4, zorder=5))
    ax.text(p[0] + o[0], p[1] + o[1], t, ha='center', va='center')
ax.plot([0, 190], [0, 0], 'k-.', lw=.7)
ax.plot([C2[0], C2[0] + 150], [C2[1], C2[1]], 'k-.', lw=.7)
momento(ax, (0, 0), 105, 'black', '$\\phi_1=80^\\circ$', (140, 62), False, 80, 0)
momento(ax, C2, 80, 'black', '$\\phi_2=97{,}5^\\circ$', (120, 55), False, 97.5, 0)
cota(ax, (0, 0), C2, '$L_1=475$ mm', 58)
cota(ax, C2, P, '$L_2=275$ mm', 78)
for q, t, d in ((G1, f"$d_1={n(b['d1'],1)}$ mm", -62), (G2, f"$d_2={n(b['d2'],1)}$ mm", 150), (P, f"$d_P={n(b['dp'],1)}$ mm", 205)):
    cota(ax, (0, 0), q, t, d, c='#999999')
momento(ax, (0, 0), 48, VE, '$\\omega_1=5{,}061$ rad/s', (150, -42), False, 330, 190)
flecha(ax, (0, 0), (150, 0), 'black', '$X$', (12, 0), 1.2)
flecha(ax, (0, 0), (0, 150), 'black', '$Y$', (-12, 0), 1.2)
ax.text(190, 300, 'Vista superior (planta)\nángulos absolutos desde $X$\n(Clase 1, p. 3)', fontsize=10, color=GR)
fin(f, 'f11_cinematica')

# ---- 1.2 dinamica en planta
f, axs = plt.subplots(2, 1, figsize=(6.5, 8.6), gridspec_kw=dict(height_ratios=[1.45, 1]))
for a in axs:
    a.set_aspect('equal')
    a.axis('off')
ax = axs[0]
ax.plot([0, C2[0], P[0]], [0, C2[1], P[1]], color='#9cc3e0', lw=8, solid_capstyle='round')
for q, i, nm in ((G1, '1', 'G_1'), (G2, '2', 'G_2'), (P, 'p', 'P')):
    ax.add_patch(Circle(q, 8, fc='gold', ec='black', zorder=8))
    flecha(ax, q, (q[0] + b[f'Ft{i}x'], q[1] + b[f'Ft{i}y']), RO, '', lw=2.2)
    ax.text(q[0] + b[f'Ft{i}x'] - 10, q[1] + b[f'Ft{i}y'], f"$F_{{t,{i.upper()}}}={n(b['Ft'+i])}$ N", color=RO, ha='right', va='center')
    flecha(ax, q, (q[0] + b[f'Fc{i}x'], q[1] + b[f'Fc{i}y']), NA, '', lw=2.2)
    ax.text(q[0] + b[f'Fc{i}x'] + 22, q[1] + b[f'Fc{i}y'] / 2 + 8, f"$F_{{c,{i.upper()}}}={n(b['Fc'+i])}$ N", color=NA, ha='left', va='center')
    ax.text(q[0] + 18, q[1] - 14, f'${nm}$', va='center')
ax.add_patch(Circle(C2, 7, fc='white', ec='black', zorder=8))
ax.text(C2[0] + 16, C2[1], '$A_2$', va='center')
ax.add_patch(Circle((0, 0), 9, fc='white', ec='black', zorder=8))
ax.text(-18, -4, '$O\\equiv A_1$', ha='right')
flecha(ax, (0, 0), (95, 0), 'black', '$X$', (12, 0), 1.1)
flecha(ax, (0, 0), (0, 95), 'black', '$Y$', (-12, 0), 1.1)
momento(ax, (0, 0), 62, GR, '', (0, 0), False, 330, 190)
ax.text(96, -38, '$\\omega$ (sentido de giro)', color=GR)
momento(ax, (0, 0), 92, VI, '', (0, 0), True, 350, 190)
ax.text(98, -92, '$\\alpha_e$ (frena: sentido contrario)', color=VI)
ax.text(135, 385, '$M_{z,e}=' + n(b['Mz']) + '$ N·m\n(antihorario,\nsobre la columna)', color=VI, va='center')
ax.set_title('a) Fuerzas de inercia en cada masa (planta)', fontsize=11)
ax.set_xlim(-400, 330)
ax.set_ylim(-115, P[1] + b['Fcpy'] + 35)
ax = axs[1]
p = np.zeros(2)
for i in ('1', '2', 'p'):
    q = p + (b[f'Ft{i}x'], b[f'Ft{i}y'])
    flecha(ax, p, q, RO, '', lw=2.2, ms=12)
    ax.text((p[0] + q[0]) / 2 + 2, (p[1] + q[1]) / 2 + 13, f"$\\vec F_{{t,{i.upper()}}}$", color=RO, ha='center', fontsize=10)
    p = q
flecha(ax, (0, 0), p, AZ, '', lw=2.2, ms=14)
ax.text(p[0] / 2 - 40, p[1] / 2 - 20, f"$|\\vec F_t|={n(b['Ftv'])}$ N  a ${n(b['angFt'],1)}^\\circ$", color=AZ, ha='center', rotation=-4)
for i in ('1', '2', 'p'):
    q = p + (b[f'Fc{i}x'], b[f'Fc{i}y'])
    flecha(ax, p, q, NA, '', lw=2.2, ms=12)
    ax.text((p[0] + q[0]) / 2 - 12, (p[1] + q[1]) / 2, f"$\\vec F_{{c,{i.upper()}}}$", color=NA, ha='right', va='center', fontsize=10)
    p = q
flecha(ax, (0, 0), p, VI, '', lw=2.8, ms=18)
ax.text(p[0] / 2 + 6, p[1] / 2 + 24, f"$|\\vec F_R|={n(b['Frv'])}$ N  a ${n(b['angFr'],1)}^\\circ$", color=VI, rotation=-34, ha='center', va='center')
ax.plot([p[0], p[0]], [p[1], 0], color=GR, lw=.7, ls=':')
ax.plot([p[0], 0], [0, 0], color=GR, lw=.7, ls=':')
cota(ax, (p[0], 0), (0, 0), f"$|F_{{R,x}}|={n(-b['Frx'])}$ N", -44)
cota(ax, (p[0], p[1]), (p[0], 0), f"$F_{{R,y}}={n(b['Fry'])}$ N", -66)
flecha(ax, (0, 0), (48, 0), 'black', '$X$', (9, 0), 1.1)
flecha(ax, (0, 0), (0, 48), 'black', '$Y$', (9, 3), 1.1)
ax.add_patch(Circle((0, 0), 4, fc='white', ec='black', zorder=8))
ax.text(8, -14, '$O$')
ax.set_title('b) Suma vectorial en el plano superior', fontsize=11)
ax.set_xlim(min(b['Ftx'], b['Frx']) - 142, 85)
ax.set_ylim(-85, max(b['Fty'], b['Fry']) + 44)
f.subplots_adjust(hspace=.06)
fin(f, 'f12_dinamica')

# ---- 1.3 estado de cargas vectoriales en la columna
f, axs = plt.subplots(1, 2, figsize=(7.4, 4.3), gridspec_kw=dict(width_ratios=[1.5, 1]))
ax = axs[0]
ax.set_aspect('equal')
zc, zs = b['z_cordon'], b['z_carga']
for rect, color in (((-175, 0, 350, 15), '#5b88a8'), ((-150, 15, 300, 25), '#d5dce2'),
                    ((-101.5, zc, 203, b['h']), '#8fb7d3'), ((-135, zs-13, 270, 13), '#d5dce2')):
    ax.add_patch(Rectangle(rect[:2], rect[2], rect[3], fc=color, ec='black'))
zF = b['z_F']
ax.add_patch(Rectangle((-125, zs), 250, 17, fc='#eef0f2', ec='black'))
ax.add_patch(Rectangle((-17.5, zs + 17), 35, zF - zs + 3, fc='#eef0f2', ec='black'))
ax.plot([0, 0], [-10, zF + 88], 'k-.', lw=.7)
cota(ax, (135, zs), (135, zF), '', -50, fs=10)
ax.text(196, (zs + zF) / 2 - 4, f"$h_F={b['hF']:.0f}$", fontsize=10)
cota(ax, (101.5, zc), (101.5, zs-13), f"{b['h']:.0f} mm", -83, fs=10)
cota(ax, (-101.5, 125), (101.5, 125), r'$\varnothing203$', 0)
for level, text in ((15, 'D1'), (zc, 'Raíz'), (zs, 'D2')):
    ax.plot([-215, 155], [level, level], color=GR, ls=':', lw=.8)
    ax.text(-220, level + (-9 if text == 'D1' else 5 if text == 'Raíz' else -4), f'{text}: $z$={level:.0f}', fontsize=9, color=GR, ha='right')
flecha(ax, (0, zF), (-125, zF), RO, f"$F_{{R,x}}={n(b['Frx'],1)}$ N", (-30, 22), 1.8)
flecha(ax, (0, zF+82), (0, zF+24), AZ, f"$F_z={n(b['Fz'],1)}$ N", (14, 24), 1.8, ha='left')
ax.plot([0], [zF], 'ko', ms=4)
ax.text(24, zF + 4, 'eje del brazo', fontsize=9)
ax.set(xlim=(-345, 265), ylim=(-15, zF+96), title='a) Alzado y planos de carga')
ax.axis('off')
ax = axs[1]
height = np.linspace(15, zF, 100)
distance = (zF - height) / 1000
mx = b['Mvx'] - distance * b['Fry']
my = b['Mvy'] + distance * b['Frx']
ax.plot(np.hypot(mx, my), height, color=VE, lw=2.0, label='$|M_f|$')
ax.plot(mx, height, color=AZ, ls='--', lw=1.0, label='$M_x$')
ax.plot(my, height, color=RO, ls=':', lw=1.2, label='$M_y$')
for y, label, value in ((15, 'D1', b['MD1']), (zc, 'Raíz', b['Mb']), (zs, 'D2', b['MD2']), (zF, '$M_v$', b['Mv'])):
    ax.scatter([value], [y], color=VE, s=10)
    offset = {'Raíz': (-7, 7), 'D1': (-7, -6)}.get(label, (8, -2))
    ax.annotate(f'{label} {value:.1f}'.replace('.', ','), (value, y), xytext=offset, textcoords='offset points', ha='right' if offset[0] < 0 else 'left', fontsize=9)
ax.set(xlabel='Momento [N·m]', ylabel='Altura [mm]', ylim=(0, zF+30), title='b) Flexión por altura')
ax.axvline(0, color='gray', lw=.6)
ax.set_xlim(-330, 345)
ax.legend(loc='upper center', bbox_to_anchor=(.5, -.2), ncol=3, frameon=False, fontsize=9, columnspacing=1., handlelength=1.5)
f.tight_layout(w_pad=1.1)
fin(f, 'f13_estado')

# ---- 2.1 seccion del cordon
f, axs = plt.subplots(2, 1, figsize=(6.5, 7.2))
for a in axs:
    a.set_aspect('equal')
    a.axis('off')
ax = axs[0]
ax.add_patch(Rectangle((40, 25), 10, 26, fc='#8fb7d3', ec='k'))
ax.add_patch(Rectangle((40, 5), 40, 20, fc='#d5dce2', ec='k'))
ax.add_patch(Polygon([(50, 25), (56, 25), (50, 31)], fc='#f6c48f', ec='k'))
ax.plot([50, 53], [25, 28], color=RO, lw=2.5)
ax.text(57.5, 31.5, '$a_w=0{,}707\\,h_w=4{,}242$', color=RO)
ax.plot([57.2, 51.8], [31, 27], color=RO, lw=.7)
cota(ax, (50, 25), (56, 25), '$h_w=6$', -5, fs=10)
cota(ax, (50, 25), (50, 31), '6', 3, fs=9)
cota(ax, (40, 45), (50, 45), 'e = 10', 0, fs=9)
ax.text(45, 36, 'tubo', ha='center', rotation=90)
ax.text(70, 14, 'brida inferior', ha='center')
ax.set_title('a) Filete y garganta (mm)', fontsize=11)
ax.set_xlim(36, 84)
ax.set_ylim(3, 53)
ax = axs[1]
r = b['rt_o']
re = b['rew']
ax.add_patch(Circle((0, 0), re, fc='#f6c48f', ec='k'))
ax.add_patch(Circle((0, 0), r, fc='white', ec='k'))
cota(ax, (0, 0), (r*np.cos(2.4), r*np.sin(2.4)), f"$r_i={n(r,1)}$", 0)
cota(ax, (0, 0), (re*np.cos(.7), re*np.sin(.7)), f"$r_e={n(re,2)}$", 0)
flecha(ax, (re*.6, -re*.58), (re*.6, -re*.30), VI, r'$\tau_t$', (13,-4))
flecha(ax, (-re*.8, -re*.3), (-re*.45, -re*.3), RO, r'$\tau_c$', (0,11))
ax.set(xlim=(-120, 120), ylim=(-113, 119), title='b) Anillo resistente de la garganta')
fin(f, 'f21_cordon')

# ---- 2.2 grupo de tornillos
f, ax = fig(6.0, 5.4)
R = b['R_D1']
outer = R + b['D1_borde']
ax.add_patch(Circle((0, 0), outer, fc='#e6ebef', ec='k'))
ax.add_patch(Circle((0, 0), b['rt_o'], fc='#8fb7d3', ec='k'))
ax.add_patch(Circle((0, 0), b['rt_i'], fc='white', ec='k'))
ax.add_patch(Circle((0, 0), R, fc='none', ec='gray', ls='--'))
for i in range(1, 7):
    k = f'D1_{i}_'
    c = np.array([b[k+'x'], b[k+'y']])
    v = np.array([b[k+'vx'], b[k+'vy']])
    ax.add_patch(Circle(c, 5.5, fc='white', ec='k', zorder=4))
    flecha(ax, c, c + v*.064, VI, '', lw=1.5, ms=11)
    q = c / R * (outer + 8)
    ha = 'center' if abs(q[0]) < 1 else ('left' if q[0] > 0 else 'right')
    ax.text(q[0], q[1], f"{i}: W={b[k+'w']:+.0f} N".replace('-', '−'), ha=ha, va='center', fontsize=9.5)
cota(ax, (0, 0), (R, 0), f'$R_{{bc}}={R:.0f}$', -35)
cota(ax, (-outer, -154), (outer, -154), f'$\\varnothing {2*outer:.0f}$', -35)
ax.text(0,-218,r'Flechas: $\vec V_i$ en planta. $W>0$: separación.',ha='center')
ax.set(xlim=(-262, 262), ylim=(-226, 183), title='Brida D1 R01 / seis pasos Ø11')
fin(f, 'f22_agujeros')

# ---- 3.1 juntas
f, axs = plt.subplots(2, 1, figsize=(6.5, 6.4))
for a in axs:
    a.set_aspect('equal')
    a.axis('off')


def junta(ax, t1, t2, la, nt, n2, cab, S, k, tit):
    W = 34
    ax.add_patch(Rectangle((-W, 0), 2 * W, t2, fc='#e6ebef', ec='k', hatch='///', lw=.8, alpha=.8))
    ax.add_patch(Rectangle((-W, t2), 2 * W, t1, fc='#cfdfea', ec='k', hatch='\\\\\\', lw=.8, alpha=.8))
    ax.add_patch(Rectangle((-5.5, 0), 11, t1 + t2, fc='white', ec='k', lw=.8))
    top = t1 + t2
    ax.add_patch(Rectangle((-10, top), 20, la, fc='#bbbbbb', ec='k'))
    ax.add_patch(Rectangle((-S / 2, top + la), S, k, fc='#808890', ec='k'))
    ax.add_patch(Rectangle((-5, -8), 10, top + la + 8, fc='#a9b1b8', ec='k', lw=.8, zorder=4))
    L = top + la
    for s in (-1, 1):
        ax.plot([s * S / 2, s * (S / 2 + L / 2 * np.tan(np.pi / 6)), s * S / 2], [L, L / 2, 0], color=RO, ls='--', lw=1.3, zorder=5)
    cota(ax, (W, t2), (W, top), nt if t1 > 10 else '', -7)
    if t1 < 10:
        ax.text(W + 12, top + 4, nt, fontsize=9.5, ha='center')
    cota(ax, (W, 0), (W, t2), '', -7)
    ax.text(W + 9, t2 / 2, n2, fontsize=9.5, va='center')
    cota(ax, (-W, 0), (-W, L), f'$L={L:g}$', 8)
    ax.text(-W + 2, L + 3, '$L_{ar}=2$', fontsize=9)
    cota(ax, (-S / 2, L + k), (S / 2, L + k), f'$S={S:g}$', 4)
    flecha(ax, (0, L + k + 17), (0, L + k + 7.5), VE, '', lw=2)
    ax.text(7, L + k + 14, '$P_i$', color=VE)
    ax.set_xlim(-54, 68)
    ax.set_ylim(-14, 74)
    ax.set_title(tit, fontsize=11)


junta(axs[0], 25, 15, 2, '$L_4=25$', '$L_3=15$', 0, 17, 6.4, 'a) D1: ISO 8765, M10×1,5 cl. 12.9')
junta(axs[1], 7, 13, 2, '$L_b=L_1-k=7$', '$L_2=13$', 0, 16, 10, 'b) D2: DIN 912, M10×1,5 cl. 8.8')
axs[0].text(0, -12, 'conos de presión a $30^\\circ$ (rojo)', color=RO, ha='center', fontsize=9.5)
axs[1].text(0, -12, 'cabeza embutida: $L_1=17$, $k=10$ → $L_b=7$', ha='center', fontsize=9.5)
fin(f, 'f31_juntas')

f, axs = plt.subplots(2, 1, figsize=(6.5, 6.2))
for ax, i in zip(axs, '12'):
    Pi, KT, KP, r, W = b['jPa' + i], b['jKT' + i], b['jKP' + i], b['jr' + i], b['jWj' + i]
    dT, dP = Pi / KT * 1e3, Pi / KP * 1e3
    ax.plot([0, dT], [0, Pi], color=AZ, lw=2)
    ax.plot([dT, dT + dP], [Pi, 0], color=NA, lw=2)
    d = W / b['jKS' + i] * 1e3
    ax.plot([dT, dT + d], [Pi, Pi + W * r / (1 + r)], color=AZ, lw=2)
    ax.plot([dT + d, dT + d], [Pi - W / (1 + r), Pi + W * r / (1 + r)], color=RO, lw=2.5)
    ax.text(dT * .42, Pi * .5, '$K_T$', color=AZ)
    ax.text(dT + dP * .75, Pi * .42, '$K_P$', color=NA)
    ax.annotate(f"$W={n(W,2)}$ kgf", (dT + d, Pi - W * .5), (dT * .45, Pi * .88), color=RO, arrowprops=dict(arrowstyle='-', color=RO, lw=.6))
    ax.axhline(Pi, color='gray', ls=':', lw=.8)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}'.replace('.', ',')))
    ax.set_xlabel('deformación [µm]')
    ax.set_ylabel('fuerza [kgf]')
    ax.set_title(f"D{i}: $P_a={Pi:.0f}$ kgf, $r={n(r,4)}$", fontsize=11)
    ax.set_xlim(0, (dT + dP) * 1.1)
    ax.set_ylim(0, Pi * 1.15)
    ax.spines[['top', 'right']].set_visible(False)
f.tight_layout()
fin(f, 'f32_diagrama')

# ---- 4.1 rodamientos
f, axs = plt.subplots(2, 1, figsize=(6.5, 7.8))
for a in axs:
    a.set_aspect('equal')
    a.axis('off')
ax = axs[0]
ax.add_patch(Rectangle((-17.5, -15), 35, 150, fc='#cdd6dd', ec='k'))
for y in (0, 40):
    for s in (-1, 1):
        ax.add_patch(Rectangle((s * 24.25 - 6.75, y - 9), 13.5, 18, fc='white', ec='k'))
        ax.plot([s * 24.25 - 6.75, s * 24.25 + 6.75], [y - 9, y + 9], 'k', lw=.6)
        ax.plot([s * 24.25 - 6.75, s * 24.25 + 6.75], [y + 9, y - 9], 'k', lw=.6)
ax.plot([0, 0], [-25, 150], 'k-.', lw=.6)
flecha(ax, (0, 100), (-60, 100), RO, f"$F_h={n(b['Fh'],1)}$ N", (6, 10), 2.4)
momento(ax, (0, 112), 26, VE, f"$M_v={n(b['Mv'],2)}$ N·m", (-70, 30), False, 160, 20)
flecha(ax, (0, 146), (0, 103), AZ, '', lw=2.4)
ax.text(10, 152, f"$F_{{ax}}=F_z={n(b['Fz'],1)}$ N", color=AZ)
flecha(ax, (-90, 40), (-33, 40), VI, '', lw=2.4)
ax.text(-66, 52, f"$R_1={n(b['R1'],1)}$ N", color=VI, va='center', ha='center')
flecha(ax, (95, 0), (33, 0), VI, '', lw=2.4)
ax.text(72, 12, f"$R_2={n(b['R2'],1)}$ N", color=VI, va='center', ha='center')
cota(ax, (17.5, 40), (17.5, 100), '$L_v=60$', -70)
cota(ax, (31, 0), (31, 40), '$L_s=40$', -84)
ax.set_xlim(-125, 150)
ax.set_ylim(-28, 165)
ax.set_title('a) Eje A1: rod. (b) FAG 32007X en «O»', fontsize=11)
ax = axs[1]
ax.add_patch(Rectangle((-10, -22), 20, 92, fc='#cdd6dd', ec='k'))
for y in (-10, 10):
    for s in (-1, 1):
        ax.add_patch(Rectangle((s * 16.75 - 6.75, y - 7), 13.5, 14, fc='white', ec='k'))
        ax.add_patch(Circle((s * 16.75, y), 4, fc='none', ec='k', lw=.8))
ax.add_patch(Rectangle((-22, 37), 44, 16, fc='#9aa7b1', ec='k'))
ax.text(0, 45, 'polea A2', ha='center', va='center', fontsize=9)
flecha(ax, (0, 0), (46, 0), RO, f"$F_{{r,2}}={n(b['FrA2'],1)}$ N", (22, -7), 2.4)
momento(ax, (0, 2), 34, VE, f"$M_{{f,2}}={n(b['MfA2'],2)}$ N·m", (-62, 34), True, 160, 30)
flecha(ax, (0, 40), (0, 4), AZ, '', lw=2.2)
ax.text(13, 31, f"$F_{{a,2}}={n(b['FaA2'],1)}$ N", color=AZ, fontsize=10)
flecha(ax, (22, 45), (70, 45), NA, f"$F_{{r,b,e}}={n(b['belt_radial_e'],1)}$ N (correa)", (-14, 11), 2)
flecha(ax, (84, 10), (25, 10), VI, '', lw=2.4)
ax.text(66, 17, f"$R_{{A}}={n(b['RA2'],1)}$ N", color=VI)
flecha(ax, (-70, -10), (-25, -10), VI, '', lw=2.4)
ax.text(-86, -20, f"$R_{{B}}={n(b['RB2'],1)}$ N", color=VI)
cota(ax, (-23.5, -10), (-23.5, 10), '$L_a=20$', 38)
cota(ax, (10, 0), (10, 45), '$45$', -96)
ax.set_xlim(-100, 112)
ax.set_ylim(-34, 80)
ax.set_title('b) Eje A2: rod. (c) FAG 7204B en «O» con precarga\n($R_A$ y $R_B$ sin la correa, como en la guía)', fontsize=11)
fin(f, 'f41_rodamientos')

# ---- 5.1 planetario
f, ax = fig(6.3, 5.2)
ax.add_patch(Circle((0, 0), 74, fc='#e6ebef', ec='k'))
ax.add_patch(Circle((0, 0), 65, fc='white', ec='gray', ls='--'))
for i in range(3):
    t = np.radians(90 + 120 * i)
    c = 39 * np.array([np.cos(t), np.sin(t)])
    ax.add_patch(Circle(c, 26, fc='#f2d7a8', ec='k'))
    ax.add_patch(Circle(c, 7.5, fc='white', ec='k'))
ax.add_patch(Circle((0, 0), 13, fc='#cfdfea', ec='k'))
flecha(ax, (0, 13), (-24, 13), RO, f"$f_1$", (-4, 4))
flecha(ax, (0, 65), (-24, 65), RO, f"$f_1$", (-4, 5))
flecha(ax, (0, 39), (42, 39), VE, f"$f_{{3(R)}}=2f_1$", (4, 7))
cota(ax, (0, 0), (39 * np.cos(np.radians(210)), 39 * np.sin(np.radians(210))), '$I=39$', 0)
momento(ax, (0, 0), 9, VI, '', (0, 0), False, 330, 30)
for (x, y), t in (((95, 60), 'Corona fija\n$Z_c=65$, $D_{p,c}=130$'), ((95, 10), 'Planeta\n$Z_p=26$, $D_{p,p}=52$'), ((95, -40), 'Solar (motor)\n$Z_s=13$, $D_{p,s}=26$')):
    ax.text(x, y, t, fontsize=10, va='center')
ax.text(-78, -88, f"Emergencia: $f_1={n(b['f1e'],1)}$ N, $f_3={n(b['f3e'],1)}$ N      Nominal: $f_1={n(b['f1n'],1)}$ N, $f_3={n(b['f3n'],1)}$ N", fontsize=10)
ax.set_xlim(-82, 165)
ax.set_ylim(-94, 80)
fin(f, 'f51_planetario')

# ---- 5.2 correa
f, ax = fig(6.5, 3.2)
C, r1, r2 = b['C'], b['Dm'] / 2, b['De2'] / 2
g = np.arcsin((r2 - r1) / C)
ax.add_patch(Circle((0, 0), r2, fc='#cfdfea', ec='k'))
ax.add_patch(Circle((C, 0), r1, fc='#f2d7a8', ec='k'))
for s in (1, -1):
    ax.plot([r2 * np.sin(g), C + r1 * np.sin(g)], [s * r2 * np.cos(g), s * r1 * np.cos(g)], color='k', lw=2.4)
cota(ax, (0, 0), (C, 0), f"$C={n(C,2)}$ mm", -70)
cota(ax, (r2 * np.sin(g), r2 * np.cos(g)), (C + r1 * np.sin(g), r1 * np.cos(g)), f"$L_r={n(b['Lr'],2)}$ mm", 12)
ax.text(0, 0, f"A2: $Z_e=30$\n$D_{{p,e}}={n(b['De2'],2)}$", ha='center', va='center', fontsize=10)
ax.text(C, 0, f"motor\n$Z_m=15$\n$D_{{p,m}}={n(b['Dm'],2)}$", ha='center', va='center', fontsize=8.5)
flecha(ax, (60, r2 * .62), (112, r1 * 1.25), RO, "$T_1$", (0, -9))
flecha(ax, (111, -r1 * 1.25), (59, -r2 * .62), AZ, "$T_2$", (0, 10))
ax.text(C + 34, 0, f"$\\theta_c={n(b['thg'],1)}^\\circ$\n$z_{{eng}}={n(b['zm'],2)}$ dientes\ncorrea 225L100\n(60 dientes, $L_p=571{{,}}5$)", fontsize=10, va='center')
ax.set_xlim(-60, 300)
ax.set_ylim(-84, 78)
fin(f, 'f52_correa')

# ---- 6.1 modelo estructural
f, ax = fig(6.5, 4.0)
ax.add_patch(Rectangle((-60, 0), 120, 14, fc='#9aa7b1', ec='k'))
ax.add_patch(Rectangle((-17.5, 14), 35, 150, fc='#cdd6dd', ec='k'))
ax.add_patch(Rectangle((-60, 144), 595, 40, fc='#b9d3e6', ec='k'))
ax.add_patch(Rectangle((475 - 12.5, 164), 25, 120, fc='#cdd6dd', ec='k'))
ax.add_patch(Rectangle((430, 212.5), 365, 33, fc='#d9e8f3', ec='k'))
ax.add_patch(Rectangle((452, 266), 175, 16, fc='#777', ec='k', alpha=.5))
for (x, y), t, o in (((0, 14), 'a', (-32, 6)), ((0, 164), 'b', (-14, 0)), ((475, 164), 'c', (-14, 0)), ((475, 229), 'd', (-26, 0)), ((475, 274), 'f', (-30, 6)), ((750, 229), 'g', (26, 4))):
    ax.plot(x, y, 'ko', ms=5, zorder=8)
    ax.text(x + o[0], y + o[1], f'({t})', fontsize=11, ha='center', va='center', zorder=8)
ax.plot([0, 475, 475, 750], [164, 164, 229, 229], 'k-.', lw=.8)
flecha(ax, (750, 229), (750, 120), AZ, '$P_g=m_P\\,g,\\ m_P\\,a_z$', (0, -12))
flecha(ax, (237.5, 164), (237.5, 90), AZ, '$W_1$', (0, -12))
flecha(ax, (612, 229), (612, 160), AZ, '$W_2$', (0, -12))
cota(ax, (0, 14), (0, 164), '$L_{A1}=150$', 95)
cota(ax, (475, 164), (475, 229), '$L_{A2}=65$', -360, fs=9)
cota(ax, (0, 14), (475, 14), '$L_1=475$', -32)
cota(ax, (475, 14), (750, 14), '$L_2=275$', -32)
ax.text(215, 203, 'eslabón 1: $150\\times40$ Al 7075-T6', fontsize=9, ha='center')
ax.text(660, 298, 'eslabón 2: $125\\times33$ Al 7075-T6', fontsize=9, ha='center')
ax.set_xlim(-130, 860)
ax.set_ylim(-48, 318)
fin(f, 'f61_modelo')

f, ax = plt.subplots(figsize=(6.5, 4.0))
casos = [('base', 'Actual: A1 $\\varnothing35$,\nA2 $\\varnothing25$, correa L'), ('d60', 'A1 $\\varnothing60$,\ncorrea L'), ('m8', 'A1 $\\varnothing60$,\n8M GT2'), ('m14', 'A1 $\\varnothing70$, A2 $\\varnothing40$,\n14M GT2'), ('dir', 'A1 $\\varnothing90$, A2 $\\varnothing50$,\nsin correa')]
y = np.arange(len(casos))
left = np.zeros(len(casos))
for k, c, t in (('ccor', NA, 'correa'), ('cA1', AZ, 'torsión A1'), ('cA2', VI, 'torsión A2'), ('cfl', VE, 'flexión')):
    v = np.array([V[q][k] for q, _ in casos])
    ax.barh(y, v, left=left, color=c, label=t, height=.6)
    left += v
for j, l in enumerate(left):
    ax.text(l + .06, j, f'{l:.2f} mm'.replace('.', ','), va='center', fontsize=10)
ax.axvline(1, color=RO, ls='--')
ax.text(1.15, -.43, 'límite 1,0 mm (Clase 4, p. 6)', color=RO, fontsize=10)
ax.set_ylim(len(casos) - .4, -.62)
ax.set_yticks(y, [t for _, t in casos])
ax.set_xlim(0, 17.5)
ax.set_xlabel('$\\delta_{XY}(g)$ en frenado de emergencia [mm]')
ax.legend(ncol=1, fontsize=10, loc='lower right', frameon=False)
ax.spines[['top', 'right']].set_visible(False)
fin(f, 'f62_flechas')

# ---- 7.1 gripper cerrado / abierto
im = {k: plt.imread(os.path.join(H, f'corte_{k}.png')) for k in ('cerrado_completo', 'abierto_completo', 'cerrado_zoom', 'abierto_zoom', 'cerrado_zoomres')}
f, axs = plt.subplots(1, 2, figsize=(10.8, 9.2))
for ax, k, t in zip(axs, ('cerrado_completo', 'abierto_completo'), ('a) CERRADO: el resorte aprieta, sin aire', 'b) ABIERTO: entra aire, carrera 6 mm')):
    ax.imshow(im[k], extent=(-95, 95, -80, 250))
    ax.axis('off')
    ax.set_title(t, fontsize=12)
L = [((0, 165), 'cilindro AEVUZ-50-25', -66, 196), ((-9, 125), 'vástago', -78, 140), ((-27, 92), 'cono de bloqueo', -70, 112), ((10, 92), 'cono de desbloqueo', 72, 116), ((24, 85), 'lengüeta', 78, 92),
     ((50, 55), 'mordaza', 82, 62), ((4, 40), 'tirante M8', 72, 40), ((-23, 20), 'resorte 1L51090', -76, 14), ((18, -25), 'arandela móvil', 72, 8), ((-47, -12), 'zapata', -80, -18), ((0, -45), 'carga $\\varnothing87{,}5$, 3 kg', 0, -45)]
for p, t, x, y in L:
    axs[0].annotate(t, p, (x, y), ha='center', va='center', fontsize=9.5, arrowprops=dict(arrowstyle='-', color='k', lw=.7), bbox=dict(fc='white', ec='#888', pad=1.5, lw=.5))
flecha(axs[0], (0, 5), (0, -22), VE, '', lw=3, ms=20)
axs[0].text(6, 2, '$F_r$', color=VE, fontsize=13)
for s in (-1, 1):
    flecha(axs[0], (s * 74, -11), (s * 49, -11), RO, '', lw=2.6, ms=18)
    flecha(axs[1], (s * 40, 20), (s * 60, 20), RO, '', lw=2.6, ms=18)
axs[0].text(-68, -4, '$N$', color=RO, fontsize=13)
axs[0].text(64, -4, '$N$', color=RO, fontsize=13)
axs[1].text(0, 20, f"$\\Delta r={n(b['dr'],3)}$ mm\npor lado", ha='center', color=RO, fontsize=10, bbox=dict(fc='white', ec='none', alpha=.8))
flecha(axs[1], (0, 122), (0, 158), AZ, '', lw=3, ms=20)
axs[1].text(8, 130, '$p\\,A_{an}$', color=AZ, fontsize=13)
for x in (-18, 18):
    axs[1].text(x, 147, 'aire', color=AZ, ha='center', fontsize=10)
f.subplots_adjust(wspace=.02)
fin(f, 'f71_cortes')

# ---- 7.2 descomposicion sobre el corte 3D
f, ax = plt.subplots(figsize=(10.8, 9.4))
ax.imshow(im['cerrado_zoom'], extent=(-48, 48, 28, 112))
ax.axis('off')
ax.set_xlim(-48, 48)
ax.set_ylim(28, 112)
c, s = np.cos(np.radians(12)), np.sin(np.radians(12))
Q = np.array([22.55, 84.0])
e = .0115
for sg in (-1, 1):
    q = np.array([sg * Q[0], Q[1]])
    nn = np.array([-sg * c, -s])           # normal cono -> lengueta: hacia el eje y hacia abajo
    tt = np.array([sg * s, -c])            # el cono baja: el roce arrastra a la lengueta hacia abajo
    if sg == -1:
        ax.plot([q[0] - sg * s * 14 * 1, q[0] + sg * s * 14], [q[1] + 14 * c, q[1] - 14 * c], 'k--', lw=.9)
    R = nn * b['Nn'] + tt * b['fco']
    flecha(ax, q - R * e, q, 'black', '', lw=2.8, ms=20)
    if sg == -1:
        flecha(ax, q - nn * b['Nn'] * e, q, VI, '', lw=2, ms=15)
        ax.text(q[0] - 12.6, q[1] + 5.6, f"$N_n={n(b['Nn'],0)}$ N", color=VI, ha='center', fontsize=12, bbox=dict(fc='white', ec='none', alpha=.85, pad=.8))
        ax.text(q[0] - 12.2, q[1] - 3.0, '', color='k')
        flecha(ax, q, q + tt * b['fco'] * e * 6, NA, '', lw=2, ms=14)
        ax.text(q[0] - 12, q[1] - 8.5, f"$f_c=\\mu_c N_n={n(b['fco'],0)}$ N\n(escala ×6)", color=NA, ha='center', fontsize=11, bbox=dict(fc='white', ec='none', alpha=.85, pad=.8))
        ax.text(-34, 101, f"$R_c={n(b['Rc'],0)}$ N", fontsize=12, ha='center', bbox=dict(fc='white', ec='none', alpha=.85, pad=.8))
        ax.plot([q[0], q[0]], [q[1], q[1] + 18], color=GR, lw=.8, ls='-.')
        ax.text(q[0] - .6, q[1] + 20, '$\\beta_c=12^\\circ$', fontsize=11, ha='center')
    else:
        flecha(ax, q - np.array([-1, 0]) * b['Nh'] * e, q, RO, '', lw=2.6, ms=18)
        ax.text(q[0] + 13.6, q[1] - 3.2, f"$N_h={n(b['Nh'],0)}$ N", color=RO, ha='center', fontsize=13, bbox=dict(fc='white', ec='none', alpha=.85, pad=.8))
        flecha(ax, q - np.array([0, -1]) * b['Vc'] * e, q, AZ, '', lw=2.6, ms=18)
        ax.text(q[0] + 10.6, q[1] + 8.6, f"$V_c=F_r/2={n(b['Vc'],0)}$ N", color=AZ, ha='center', fontsize=12, bbox=dict(fc='white', ec='none', alpha=.85, pad=.8))
        ax.text(36, 101, f"$R_c={n(b['Rc'],0)}$ N", fontsize=12, ha='center', bbox=dict(fc='white', ec='none', alpha=.85, pad=.8))
    flecha(ax, (sg * 46, 64.5), (sg * 37.5, 64.5), RO, '', lw=2.6, ms=18)
ax.text(0, 64.5, f"la mordaza avanza hacia el eje con $N_h={n(b['Nh'],0)}$ N", ha='center', color=RO, fontsize=11.5, bbox=dict(fc='white', ec=RO, lw=.6, pad=2))
flecha(ax, (0, 50), (0, 33), VE, '', lw=3.4, ms=24)
ax.text(2, 38, f"$F_r={n(b['F1r'],0)}$ N (resorte tira del tirante hacia abajo)", color=VE, fontsize=12, bbox=dict(fc='white', ec='none', alpha=.85, pad=.8))
for (x, y), t in (((0, 100.8), 'cono de bloqueo'), ((0, 93.4), 'cono de desbloqueo'), ((-16.5, 88), 'lengüeta'), ((-41, 58), 'mordaza'), ((-19, 41), 'resorte')):
    ax.text(x, y, t, ha='center', va='center', fontsize=9.5, bbox=dict(fc='white', ec='none', alpha=.7, pad=.8))
fin(f, 'f72_fuerzas')

# ---- 7.3 triangulo de fuerzas y DCL de la carga
f, axs = plt.subplots(2, 1, figsize=(6.5, 6.8))
for a in axs:
    a.set_aspect('equal')
    a.axis('off')
ax = axs[0]
k = .01
A = np.zeros(2)
B_ = np.array([-b['Nh'] * k, 0])
D = B_ + (0, -b['Vc'] * k)
flecha(ax, A, B_, RO, '')
flecha(ax, B_, D, AZ, '')
flecha(ax, A, D, 'k', '', lw=2.6)
ax.text(-5, .45, f"$N_h={n(b['Nh'],1)}$ N", color=RO, ha='center')
ax.text(-11.9, -1.6, f"$V_c={n(b['Vc'],0)}$ N", color=AZ, ha='center')
ax.text(-4.4, -2.5, f"$R_c={n(b['Rc'],1)}$ N", ha='center', rotation=17.7)
ax.text(1.9, -.5, '$\\beta_c+\\varphi_c=17{,}71^\\circ$', fontsize=10, ha='center')
ax.text(-6, -4.9, f"$N_h=V_c/\\tan(\\beta_c+\\varphi_c)$\namplificación $N_h/V_c={n(b['amp'],2)}$", ha='center', fontsize=11)
ax.set_xlim(-13.6, 3.8)
ax.set_ylim(-5.8, 1.2)
ax.set_title('a) Triángulo de fuerzas en una lengüeta', fontsize=11)
ax = axs[1]
ax.add_patch(Rectangle((-43.75, -63.7), 87.5, 63.7, fc='#f2d7c3', ec='k'))
ax.plot([-43.75, 43.75], [-21.24, -21.24], 'k:', lw=.8)
for s in (-1, 1):
    flecha(ax, (s * 78, -10.6), (s * 44, -10.6), RO, '', lw=2.4)
    flecha(ax, (s * 47, -24), (s * 47, 10), VE, '', lw=2)
ax.text(-66, -2, '$N$', color=RO, fontsize=13)
ax.text(84, -10, '$N$', color=RO, fontsize=13)
ax.text(-58, 14, '$\\mu_g N$', color=VE, fontsize=12)
ax.text(52, 14, '$\\mu_g N$', color=VE, fontsize=12)
ax.plot(0, -31.85, 'ko')
flecha(ax, (0, -31.85), (0, -74), AZ, '', lw=2.4)
ax.text(3, -78, f"$F_{{v,g}}=m_c(g+a_z)={n(b['gFv'],2)}$ N", color=AZ, fontsize=10.5)
flecha(ax, (0, -31.85), (38, -31.85), VI, '', lw=2.4)
ax.text(-41, -42, f"$F_{{h,g}}={n(b['gFh'],2)}$ N", color=VI, fontsize=10.5)
cota(ax, (43.75, -63.7), (43.75, 0), f"$h_c={n(b['hp'],2)}$", -52)
cota(ax, (43.75, -21.24), (43.75, 0), f"$h_c/3$", -24, fs=9)
cota(ax, (-43.75, -63.7), (43.75, -63.7), '$\\varnothing87{,}5$', -26)
ax.set_xlim(-92, 100)
ax.set_ylim(-100, 24)
ax.set_title('b) DCL de la carga', fontsize=11)
fin(f, 'f73_triangulo')
print('ok')
