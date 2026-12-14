# -*- coding: utf-8 -*-
"""Figuras de post-proceso a partir de los resultados nativos de Inventor (.fmsh/.fres): corte de la garganta, comparacion por angulo y contacto en D1."""
import json
import os
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.tri import Triangulation
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import leer_fem_inventor as L
import garganta as G
import fuerzas_nodales as N
plt.rcParams.update({'font.size': 11, 'axes.grid': False})
from matplotlib.ticker import FuncFormatter
COMA = FuncFormatter(lambda v, _: ('%g' % round(v, 6)).replace('.', ','))
CAP = os.path.join(HERE, 'Capturas')
C1 = os.path.join(HERE, 'FEM_01_Cordon_tubo_brida/AIP/FEA')
C2 = os.path.join(HERE, 'FEM_02_Brida_D1_agujeros/AIP/FEA')


def corte():
    d = L.leer(C1)
    C = G.Campo(d, lambda c: (np.hypot(c[:, 0], c[:, 1]) > 88) & (np.hypot(c[:, 0], c[:, 1]) < 116) & (c[:, 2] > 30) & (c[:, 2] < 62), modo='nodal')
    t = np.radians(105)
    r, z = np.meshgrid(np.linspace(89.6, 112, 260), np.linspace(33.5, 58, 280))
    dentro = ((z < 39.8) | ((z >= 39.8) & (z < 40) & (r > 101.5)) | ((z >= 40) & (r >= 91.5) & (r <= 101.5)) | ((z >= 40) & (r > 101.5) & (r - 101.5 + z - 40 <= 6))) & (r >= 91.5)
    v = np.full(r.shape, np.nan)
    p = np.c_[r[dentro] * np.cos(t), r[dentro] * np.sin(t), z[dentro]]
    v[dentro] = G.vm(C.en(p))
    fig, ax = plt.subplots(figsize=(8.6, 7.4))
    h = ax.contourf(r, z, v, levels=np.linspace(0, 8, 33), cmap='jet', extend='max')
    fig.colorbar(h, label='Von Mises [MPa]', format=COMA)
    ax.plot([91.5, 101.5, 101.5, 107.5, 112], [40, 40, 40, 40, 40], color='k', lw=.8, ls=':')
    ax.plot([101.5, 101.5, 107.5], [58, 46, 40], 'k', lw=1.2)
    ax.plot([107.5, 112], [40, 40], 'k', lw=1.2)
    ax.plot([91.5, 91.5], [40, 58], 'k', lw=1.2)
    ax.plot([91.5, 101.5], [39.9, 39.9], 'k', lw=2.4)
    ax.plot([101.5, 104.5], [40, 43], 'w', lw=2.6)
    ax.plot([101.5, 104.5], [40, 43], 'm--', lw=1.8)
    ax.annotate('garganta\n$a_g=4{,}24$ mm', (103.4, 41.9), (106.2, 48.5), arrowprops=dict(arrowstyle='->'), ha='left')
    ax.annotate('raíz: singularidad,\nno se usa su pico', (101.5, 39.9), (93, 34.6), arrowprops=dict(arrowstyle='->', color='w'), color='w')
    ax.text(96.5, 55.5, 'tubo', ha='center', color='w', weight='bold')
    ax.text(107.5, 35.5, 'brida D1', ha='center', color='w', weight='bold')
    ax.text(94.2, 40.9, 'holgura 0,2 mm', color='w', fontsize=9)
    ax.set(xlabel='$r$ [mm]', ylabel='$z$ [mm]', aspect='equal', xlim=(89.5, 112), ylim=(33.5, 58))
    ax.set_title('Corte del cordón en $\\theta=105°$ (malla de 0,8 mm)')
    for _a in fig.axes[:1]:
        _a.xaxis.set_major_formatter(COMA); _a.yaxis.set_major_formatter(COMA)
    fig.tight_layout()
    fig.savefig(os.path.join(CAP, 'G1_corte_garganta.png'), dpi=170)
    plt.close(fig)
    del d, C
    o, _ = G.analisis(C1)
    _, ti = G.analisis(C1)
    fn, tf = N.analisis(C1, 36)
    fig, ax = plt.subplots(figsize=(9.4, 5.2))
    ax.plot(ti[:, 0], ti[:, 8], 'k', lw=2, label='cálculo (Clase 6), línea media')
    k = np.ones(15) / 15
    s = np.convolve(np.r_[ti[-7:, 4], ti[:, 4], ti[:7, 4]], k, 'valid')
    ax.plot(ti[:, 0], s, color='tab:blue', lw=1.6, label='FEM: integración de tensiones (media móvil 15°)')
    ax.plot(tf[:, 0], tf[:, 7], 'o-', color='tab:red', ms=4, lw=1.2, label='FEM: fuerzas nodales')
    ax.axhline(o['informe_VMw'], color='gray', ls='--', label='valor del informe (cota con máximos sumados): %s MPa' % ('%.2f' % o['informe_VMw']).replace('.', ','))
    ax.set(xlabel='$\\theta$ [°]', ylabel='$\\sqrt{\\sigma_z^2+3\\tau^2}$ en la garganta [MPa]', xlim=(0, 360), ylim=(0, 4.2), xticks=range(0, 361, 45))
    ax.grid(alpha=.3)
    ax.legend(loc='lower right', fontsize=9.5)
    for _a in fig.axes[:1]:
        _a.xaxis.set_major_formatter(COMA); _a.yaxis.set_major_formatter(COMA)
    fig.tight_layout()
    fig.savefig(os.path.join(CAP, 'G2_garganta_por_angulo.png'), dpi=170)
    plt.close(fig)


def contacto():
    X, T, S, _, _ = L.leer(C2)
    caras = []
    for a, b, c in ((0, 1, 2), (0, 1, 3), (1, 2, 3), (0, 2, 3)):
        ok = (X[T[:, [a, b, c]], 2] < 1e-6).all(1)
        caras.append(T[ok][:, [a, b, c]])
    F = np.vstack(caras)
    n, inv = np.unique(F, return_inverse=True)
    tri = Triangulation(X[n, 0], X[n, 1], inv.reshape(F.shape))
    fig, ax = plt.subplots(figsize=(8.8, 7.4))
    p = -S[n, 2]
    lim = np.r_[np.linspace(-.5, 0, 6), np.linspace(1, 18, 18)]
    h = ax.tricontourf(tri, np.clip(p, -.5, 18), levels=lim, cmap='turbo')
    fig.colorbar(h, label='presión de contacto en la base [MPa] (negativa: tiende a abrir)', format=COMA)
    ax.tricontour(tri, p, levels=[0], colors='w', linewidths=1)
    for i in range(6):
        t = np.pi * i / 3
        ax.text(150 * 1.06 * np.cos(t), 150 * 1.06 * np.sin(t), str(i + 1), ha='center', va='center', weight='bold')
    ax.set(aspect='equal', xlabel='$x$ [mm]', ylabel='$y$ [mm]', xlim=(-172, 172), ylim=(-172, 172))
    ax.set_title('Brida D1, precarga de %d kgf y carga de emergencia\n(línea blanca: presión nula; modelo lineal adherido)' % N.B['jPa1'])
    for _a in fig.axes[:1]:
        _a.xaxis.set_major_formatter(COMA); _a.yaxis.set_major_formatter(COMA)
    fig.tight_layout()
    fig.savefig(os.path.join(CAP, 'G3_contacto_D1.png'), dpi=170)
    plt.close(fig)


if __name__ == '__main__':
    contacto()
    corte()
    print('ok')
