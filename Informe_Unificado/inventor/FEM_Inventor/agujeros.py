# -*- coding: utf-8 -*-
"""Tensiones en la pared de los seis agujeros D1 (FEM nativo de Inventor) y contraste con el calculo de ligamento y de aplastamiento."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import leer_fem_inventor as L
import fuerzas_nodales as N
B = json.load(open(os.path.join(HERE, '../../calculo/resultados.json')))['base']


def analisis(carpeta):
    X, T, S, U, _ = L.leer(carpeta)
    f = N.fuerzas(X, T, U)
    F = np.zeros_like(X)
    np.add.at(F, T.ravel(), f.reshape(-1, 3))
    r = np.hypot(X[:, 0], X[:, 1])
    pie = X[:, 2] > 27.99
    fondo = X[:, 2] < 1e-3
    o = dict(nodos=len(X), elementos=len(T), u_max_mm=float(np.linalg.norm(U, axis=1).max()),
             reaccion_pie=F[pie & (r < 108)].sum(0).tolist(), reaccion_pie_M=(np.cross(X, F)[pie & (r < 108)].sum(0) / 1e3).tolist(), reaccion_fondo=F[fondo].sum(0).tolist(),
             suma_V=[-sum(B['D1_%d_vx' % i] for i in range(1, 7)), -sum(B['D1_%d_vy' % i] for i in range(1, 7))], Mz=B['Mz'])
    M = np.stack([S[:, [0, 3, 5]], S[:, [3, 1, 4]], S[:, [5, 4, 2]]], 1)
    pr = np.linalg.eigvalsh(M)
    vm = np.sqrt(.5 * ((S[:, 0] - S[:, 1]) ** 2 + (S[:, 1] - S[:, 2]) ** 2 + (S[:, 2] - S[:, 0]) ** 2) + 3 * (S[:, 3:] ** 2).sum(1))
    for i in range(1, 7):
        x, y, vx, vy = (B['D1_%d_%s' % (i, k)] for k in ('x', 'y', 'vx', 'vy'))
        d = np.hypot(X[:, 0] - x, X[:, 1] - y)
        w = (abs(d - 5.5) < .02) & (X[:, 2] > 2) & (X[:, 2] < 23)
        V = np.hypot(vx, vy)
        n = np.c_[X[w, 0] - x, X[w, 1] - y] / d[w, None]
        c = -(n @ [vx, vy]) / V                    # coseno respecto del sentido de la carga aplicada
        srr = np.einsum('ni,nij,nj->n', n, M[w][:, :2, :2], n)
        q = np.c_[-n[:, 1], n[:, 0]]
        stt = np.einsum('ni,nij,nj->n', q, M[w][:, :2, :2], q)
        pc = 4 * V / (np.pi * 11 * 25)              # pico de presion con reparto coseno
        o['agujero_%d' % i] = dict(V=V, nodos=int(w.sum()), vm_max=vm[w].max(), vm_medio=vm[w].mean(), s1_max=pr[w, 2].max(), s3_min=pr[w, 0].min(), aro_max=stt.max(), aro_95=float(np.percentile(stt, 99)),
                                   radial_min=srr.min(), radial_frente=srr[c > .985].mean(), presion_coseno=pc, aplast_nominal=V / (11 * 25), ligamento=V / B['Anet'] * B['Kth'])
    return o


if __name__ == '__main__':
    o = analisis(sys.argv[1])
    for k, v in o.items():
        print(k, {a: round(float(b), 3) for a, b in v.items()} if isinstance(v, dict) else np.round(v, 4).tolist())
    print('informe: smax %.3f  sapl %.3f  snom %.3f' % (B['smax'], B['sapl'], B['snom']))
    if len(sys.argv) > 2:
        json.dump(o, open(os.path.join(HERE, sys.argv[2]), 'w'), indent=1, default=float)
