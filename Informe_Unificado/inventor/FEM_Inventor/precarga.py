# -*- coding: utf-8 -*-
"""Presion de contacto, separacion y deslizamiento en la cara de apoyo de la brida D1, con la precarga adoptada (FEM nativo de Inventor, apoyo adherido)."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import leer_fem_inventor as L
B = json.load(open(os.path.join(HERE, '../../calculo/resultados.json')))['base']


def analisis(carpeta, S=None):
    X, T, S0, U, _ = L.leer(carpeta)
    S = S0 if S is None else S
    # caras de 6 nodos en z=0: integracion con los nodos medios (peso A/3 cada uno)
    caras = []
    for a, b, c, m, n, p in ((0, 1, 2, 4, 5, 6), (0, 1, 3, 4, 8, 7), (1, 2, 3, 5, 9, 8), (0, 2, 3, 6, 9, 7)):
        ok = (X[T[:, [a, b, c]], 2] < 1e-6).all(1)
        caras.append(T[ok][:, [a, b, c, m, n, p]])
    C = np.vstack(caras)
    P = X[C[:, :3]]
    ar = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2
    med = C[:, 3:]
    w = np.repeat(ar / 3, 3)
    i = med.ravel()
    sz, txz, tyz = S[i, 2], S[i, 5], S[i, 4]
    tau = np.hypot(txz, tyz)
    F = np.array([(txz * w).sum(), (tyz * w).sum(), (sz * w).sum()])
    o = dict(nodos=len(X), elementos=len(T), u_max_mm=float(np.linalg.norm(U, axis=1).max()), area=w.sum(), area_teorica=np.pi * (150 ** 2 - 91.5 ** 2 - 6 * 5.5 ** 2), reaccion_integrada=F.tolist(),
             compresion_total=-(sz * w)[sz < 0].sum(), traccion_total=(sz * w)[sz > 0].sum(), area_traccionada_pct=100 * w[sz > 0].sum() / w.sum(), sz_max=float(np.percentile(sz, 99.9)))
    zona, libre = [], 0
    for k in range(1, 7):
        x, y = B['D1_%d_x' % k], B['D1_%d_y' % k]
        d = np.hypot(X[i, 0] - x, X[i, 1] - y)
        m = d < 24
        N = -(sz * w)[m].sum()
        V = np.hypot((txz * w)[m].sum(), (tyz * w)[m].sum())
        o['perno_%d' % k] = dict(N=N, V=V, mu_requerido=V / N, factor_desliz=.15 * N / V, V_informe=B['D1_%d_v' % k], W_informe=B['D1_%d_w' % k],
                                 radio_compresion=float(np.max([rr for rr in np.arange(6, 30, 1.) if -(sz * w)[(d >= rr) & (d < rr + 1)].sum() > 0] or [0])), sz_min=sz[m].min())
    mm = sz < -.05
    o['Pa'] = B['jPa1']
    o['mu_local_99'] = float(np.percentile(tau[mm] / -sz[mm], 99))
    return o


if __name__ == '__main__':
    o = analisis(sys.argv[1])
    for k, v in o.items():
        print(k, {a: round(float(b), 3) for a, b in v.items()} if isinstance(v, dict) else np.round(v, 4).tolist())
    if len(sys.argv) > 2:
        json.dump(o, open(os.path.join(HERE, sys.argv[2]), 'w'), indent=1, default=float)
