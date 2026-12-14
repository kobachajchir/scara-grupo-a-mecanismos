# -*- coding: utf-8 -*-
"""Tension media en la garganta por fuerzas nodales internas (metodo insensible a la malla: no usa el pico de la raiz).
f_e = suma de B^T sigma dV en los elementos del lado del tubo; en los nodos compartidos con el lado de la brida esa fuerza es la que cruza la garganta."""
import json
import os
import sys
from math import pi
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import leer_fem_inventor as L
B = json.load(open(os.path.join(HERE, '../../calculo/resultados.json')))['base']
ORD = ((0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3))
DL = np.array([[-1, -1, -1], [1, 0, 0], [0, 1, 0], [0, 0, 1]], float)


def fuerzas(X, T, U, E=19500 * 9.80665, nu=.29):
    mu, la = E / 2 / (1 + nu), E * nu / (1 + nu) / (1 - 2 * nu)
    a, b = .5854101966249685, .1381966011250105
    Xe, Ue, f = X[T], U[T], np.zeros((len(T), 10, 3))
    for k in range(4):
        l = np.full(4, b)
        l[k] = a
        dN = np.vstack([(4 * l[i] - 1) * DL[i] for i in range(4)] + [4 * (l[i] * DL[j] + l[j] * DL[i]) for i, j in ORD])
        J = np.einsum('ni,enj->eij', dN, Xe)
        g = np.linalg.solve(J, np.broadcast_to(dN.T, (len(T), 3, 10)))           # (e,3,10)
        G = np.einsum('ein,enj->eij', g, Ue)
        e = (G + G.transpose(0, 2, 1)) / 2
        s = 2 * mu * e + la * np.trace(e, axis1=1, axis2=2)[:, None, None] * np.eye(3)
        f += np.einsum('eij,ejn->eni', s, g) * (abs(np.linalg.det(J)) / 24)[:, None, None]
    return f


def analisis(carpeta, ns=24):
    X, T, S, U, _ = L.leer(carpeta)
    ro, z0 = 101.5, 40.
    c = X[T[:, :4]].mean(1)
    r = np.hypot(c[:, 0], c[:, 1])
    cerca = (r < 115) & (r > 88) & (c[:, 2] > 30) & (c[:, 2] < 60)
    tubo = cerca & np.where(r > ro, (c[:, 2] - z0) > (r - ro), c[:, 2] > z0)
    A, Bx = T[tubo], T[cerca & ~tubo]
    com = np.intersect1d(A, Bx)
    f = fuerzas(X, A, U)
    F = np.zeros_like(X)
    np.add.at(F, A.ravel(), f.reshape(-1, 3))
    Fn, P = F[com], X[com]
    R = -Fn                                             # accion del cordon sobre la brida = cargas
    M = np.cross(P - [0, 0, z0], R).sum(0) / 1e3
    Fa = np.array([B['Frx'], B['Fry'], -B['Fz']])
    Ma = np.array([B['Mbx'], B['Mby'], B['Mz']])
    Fs = R.sum(0)
    if Fs @ Fa < 0:
        R, M, Fs = -R, -M, -Fs
    th = np.arctan2(P[:, 1], P[:, 0]) % (2 * pi)
    # reparto por sectores con funcion sombrero (cada nodo se reparte entre los dos sectores vecinos)
    d = 2 * pi / ns
    cen = np.arange(ns) * d
    e = np.c_[np.cos(th), np.sin(th), 0 * th]
    q = np.c_[-np.sin(th), np.cos(th), 0 * th]
    comp = np.c_[(R * e).sum(1), (R * q).sum(1), R[:, 2]]
    tr = np.zeros((ns, 3))
    i0 = np.floor(th / d).astype(int)
    fr = th / d - i0
    np.add.at(tr, i0 % ns, comp * (1 - fr)[:, None])
    np.add.at(tr, (i0 + 1) % ns, comp * fr[:, None])
    tr /= B['Aw'] / ns                                  # tension media sobre el area de garganta del informe

    def ana(t, rr):
        return np.c_[(Fa[0] * np.cos(t) + Fa[1] * np.sin(t)) / B['Aw'],
                     Ma[2] * 1e3 * rr / B['Jpw'] + (-Fa[0] * np.sin(t) + Fa[1] * np.cos(t)) / B['Aw'],
                     (Ma[0] * np.sin(t) - Ma[1] * np.cos(t)) * 1e3 * rr / B['Jxw'] - B['Fz'] / B['Aw']]
    eq2 = lambda a: np.sqrt(a[:, 2] ** 2 + 3 * a[:, 1] ** 2)
    fib = ana(cen, B['rew'])
    k = eq2(tr).argmax()
    med = ana(cen, (ro + B['rew']) / 2)
    o = dict(nodos=len(X), elementos=len(T), nodos_garganta=len(com), F_garganta=Fs.tolist(), F_cargas=Fa.tolist(), M_garganta=M.tolist(), M_cargas=Ma.tolist(),
             err_F_pct=100 * np.linalg.norm(Fs - Fa) / np.linalg.norm(Fa), err_M_pct=100 * np.linalg.norm(M - Ma) / np.linalg.norm(Ma),
             fem_axial=abs(tr[:, 2]).max(), ana_axial=abs(med[:, 2]).max(), fem_tangencial=abs(tr[:, 1]).max(), ana_tangencial=abs(med[:, 1]).max(),
             fem_radial=abs(tr[:, 0]).max(), ana_radial=abs(med[:, 0]).max(),
             fem_equivalente=eq2(tr).max(), ana_equivalente_linea_media=eq2(med).max(), ana_equivalente_fibra_externa=eq2(fib).max(),
             ang_fem=float(np.degrees(cen[k])), ang_ana=float(np.degrees(cen[eq2(med).argmax()])), informe_VMw=B['VMw'])
    for n, a, b in (('axial', 'fem_axial', 'ana_axial'), ('tangencial', 'fem_tangencial', 'ana_tangencial'),
                    ('equivalente', 'fem_equivalente', 'ana_equivalente_linea_media'), ('equivalente_vs_fibra', 'fem_equivalente', 'ana_equivalente_fibra_externa')):
        o['dif_%s_pct' % n] = 100 * (o[a] / o[b] - 1)
    vm = np.sqrt(.5 * ((S[:, 0] - S[:, 1]) ** 2 + (S[:, 1] - S[:, 2]) ** 2 + (S[:, 2] - S[:, 0]) ** 2) + 3 * (S[:, 3:] ** 2).sum(1))
    o['vm_pico_nodal'], o['u_max_mm'] = vm.max(), np.linalg.norm(U, axis=1).max()
    # seccion del tubo: puntos nodales de la cara exterior a media altura
    w = (abs(np.hypot(X[:, 0], X[:, 1]) - ro) < .02) & (abs(X[:, 2] - 150) < 4)
    t, z = np.arctan2(X[w, 1], X[w, 0]), X[w, 2]
    mx, my = B['MD2x'] - B['Fry'] * (270 - z) / 1e3, B['MD2y'] + B['Frx'] * (270 - z) / 1e3
    sa = (mx * np.sin(t) - my * np.cos(t)) * 1e3 * ro / (B['Jtub'] / 2) - B['Fz'] / B['Atub']
    ta = B['Mz'] * 1e3 * ro / B['Jtub'] + 2 * (-Fa[0] * np.sin(t) + Fa[1] * np.cos(t)) / B['Atub']
    va = np.sqrt(sa ** 2 + 3 * ta ** 2)
    o.update(tubo_fem=vm[w].max(), tubo_ana=va.max(), tubo_dif_pct=100 * (vm[w].max() / va.max() - 1), tubo_rms_pct=100 * np.sqrt(((vm[w] - va) ** 2).mean() / (va ** 2).mean()))
    return o, np.c_[np.degrees(cen), tr, med, eq2(tr), eq2(med)]


if __name__ == '__main__':
    o, tabla = analisis(sys.argv[1])
    o = {k: (v if isinstance(v, (list, int)) else float(v)) for k, v in o.items()}
    for k, v in o.items():
        print('%-32s' % k, np.round(v, 4).tolist())
    if len(sys.argv) > 2:
        json.dump(o, open(os.path.join(HERE, sys.argv[2]), 'w'), indent=1)
        np.savetxt(os.path.join(HERE, sys.argv[2].replace('.json', '.csv')), tabla, delimiter=';', fmt='%.4f', comments='',
                   header='angulo;rad_fem;tan_fem;axi_fem;rad_ana;tan_ana;axi_ana;eq_fem;eq_ana')
