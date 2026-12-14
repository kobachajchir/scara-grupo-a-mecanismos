# -*- coding: utf-8 -*-
"""Integra el FEM nativo de Inventor sobre la garganta del cordon inferior y sobre una seccion del tubo, y compara con el calculo analitico."""
import json
import os
import sys
from math import pi
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import leer_fem_inventor as L
B = json.load(open(os.path.join(HERE, '../../calculo/resultados.json')))['base']
DL = np.array([[-1, -1, -1], [1, 0, 0], [0, 1, 0], [0, 0, 1]], float)
EY, NU = 19500 * 9.80665, .29
MU, LA = EY / 2 / (1 + NU), EY * NU / (1 + NU) / (1 - 2 * NU)
ORD = ((0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3))


class Campo:
    def __init__(s, datos, zona, celda=4., modo='elem'):
        s.modo = modo
        s.X, T, s.S, s.U = datos[0], datos[1], datos[2], datos[3]
        T = T[zona(s.X[T[:, :4]].mean(1))]
        Xv = s.X[T[:, :4]]
        s.Tz, s.x0, s.celda, s.grid = T, Xv[:, 0], celda, {}
        s.inv = np.linalg.inv((Xv[:, 1:] - Xv[:, :1]).transpose(0, 2, 1))
        lo, hi = np.floor(Xv.min(1) / celda).astype(int), np.floor(Xv.max(1) / celda).astype(int)
        for e in range(len(T)):
            for i in range(lo[e, 0], hi[e, 0] + 1):
                for j in range(lo[e, 1], hi[e, 1] + 1):
                    for k in range(lo[e, 2], hi[e, 2] + 1):
                        s.grid.setdefault((i, j, k), []).append(e)

    def en(s, p):
        """Tension nodal interpolada (forma cuadratica) dentro del elemento que contiene a cada punto."""
        out = np.full((len(p), 6), np.nan)
        for n, q in enumerate(p):
            ids = s.grid.get(tuple(np.floor(q / s.celda).astype(int)))
            if ids is None:
                continue
            ids = np.array(ids)
            lb = np.einsum('eij,ej->ei', s.inv[ids], q - s.x0[ids])
            lb = np.c_[1 - lb.sum(1), lb]
            k = lb.min(1).argmax()
            if lb[k].min() < -.35:
                continue
            a = np.clip(lb[k], 0, 1)
            a /= a.sum()
            con = s.Tz[ids[k]]
            if s.modo == 'nodal':
                N = np.r_[a * (2 * a - 1), [4 * a[i] * a[j] for i, j in ORD]]
                out[n] = N @ s.S[con]
            else:                       # tension del elemento a partir de los desplazamientos nodales
                dN = np.vstack([(4 * a[i] - 1) * DL[i] for i in range(4)] + [4 * (a[i] * DL[j] + a[j] * DL[i]) for i, j in ORD])
                J = dN.T @ s.X[con]
                G = np.linalg.solve(J, dN.T @ s.U[con])
                e = (G + G.T) / 2
                t = 2 * MU * e + LA * np.trace(e) * np.eye(3)
                out[n] = t[0, 0], t[1, 1], t[2, 2], t[0, 1], t[1, 2], t[0, 2]
        return out


def tensor(s):
    return np.stack([s[:, [0, 3, 5]], s[:, [3, 1, 4]], s[:, [5, 4, 2]]], 1)


def vm(s):
    return np.sqrt(.5 * ((s[:, 0] - s[:, 1]) ** 2 + (s[:, 1] - s[:, 2]) ** 2 + (s[:, 2] - s[:, 0]) ** 2)
                   + 3 * (s[:, 3] ** 2 + s[:, 4] ** 2 + s[:, 5] ** 2))


def seccion(C, r, z, wl, n_rz, nt=180):
    th = (np.arange(nt) + .5) * 2 * pi / nt
    filas, F, M, A, falt = [], np.zeros(3), np.zeros(3), 0., 0
    for t in th:
        e, u = np.array([np.cos(t), np.sin(t), 0]), np.array([0, 0, 1.])
        p = np.outer(r, e) + np.outer(z, u)
        s = C.en(p)
        ok = ~np.isnan(s[:, 0])
        falt += (~ok).sum()
        s = np.where(ok[:, None], s, 0)
        w = np.where(ok, wl * r, 0)
        w = w * (wl * r).sum() / w.sum() * 2 * pi / nt
        tr = tensor(s) @ (n_rz[0] * e + n_rz[1] * u)
        F += (tr * w[:, None]).sum(0)
        M += (np.cross(p, tr) * w[:, None]).sum(0)
        A += w.sum()
        g = (tr * (w / w.sum())[:, None]).sum(0)
        filas.append((t, g @ e, g @ np.cross(u, e), g @ u))
    return np.array(filas), F, M, A, falt


def analisis(carpeta):
    datos = L.leer(carpeta)
    o = {'nodos': len(datos[0]), 'elementos': len(datos[1])}
    g, gw = np.polynomial.legendre.leggauss(8)
    ro, ri, z0, leg = 101.5, 91.5, 40., 6.
    Fa = np.array([B['Frx'], B['Fry'], -B['Fz']])
    Ma = np.array([B['Mbx'], B['Mby'], B['Mz']])
    X = datos[0]
    o['vm_pico_global'] = vm(datos[2]).max()
    o['u_max_mm'] = np.linalg.norm(datos[3], axis=1).max()
    # --- garganta: de la raiz (ro, z0) al medio de la cara (ro+3, z0+3); normal hacia el tubo
    g2, gw2 = np.polynomial.legendre.leggauss(24)
    q = (g2 + 1) / 2                       # s = q^2: concentra puntos en la raiz, donde la tension crece como 1/raiz(s)
    sg, gwt = q ** 2, gw2 * q              # ds = 2 q dq, dq = dg/2
    C = Campo(datos, lambda c: (np.hypot(c[:, 0], c[:, 1]) > 96) & (np.hypot(c[:, 0], c[:, 1]) < 113) & (c[:, 2] > 36) & (c[:, 2] < 52))
    f, F, M, A, falt = seccion(C, ro + 3 * sg, z0 + 3 * sg, gwt * leg / 2 ** .5, (-2 ** -.5, 2 ** -.5), 360)
    M = (M - np.cross([0, 0, z0], F)) / 1e3
    o.update(puntos_fuera=int(falt), area_garganta=A, area_analitica=B['Aw'], F_garganta=F.tolist(), F_cargas=Fa.tolist(), M_garganta=M.tolist(), M_cargas=Ma.tolist())
    t, rad, tan, axi = f.T
    # analitico de la Clase 6 (J, I y A de la garganta abatida), evaluado en la misma linea media
    rr = (ro + B['rew']) / 2

    def ana(th, r):
        return ((Ma[0] * np.sin(th) - Ma[1] * np.cos(th)) * 1e3 * r / B['Jxw'] - B['Fz'] / B['Aw'],
                Ma[2] * 1e3 * r / B['Jpw'] + (-Fa[0] * np.sin(th) + Fa[1] * np.cos(th)) / B['Aw'],
                (Fa[0] * np.cos(th) + Fa[1] * np.sin(th)) / B['Aw'])
    sa, ta, ra = ana(t, rr)
    eq = lambda s, q: np.sqrt(s ** 2 + 3 * q ** 2)
    efe, ean, erad = eq(axi, tan), eq(sa, ta), np.sqrt(axi ** 2 + 3 * (tan ** 2 + rad ** 2))
    for n, a, b in (('axial', axi, sa), ('tangencial', tan, ta), ('equivalente', efe, ean)):
        o['fem_%s' % n], o['ana_%s' % n] = abs(a).max(), abs(b).max()
        o['dif_%s_pct' % n] = 100 * (abs(a).max() / abs(b).max() - 1)
    o['fem_radial'], o['ana_radial'] = abs(rad).max(), abs(ra).max()
    o['fem_eq_con_radial'] = erad.max()
    o['ang_fem'], o['ang_ana'] = np.degrees(t[efe.argmax()]), np.degrees(t[ean.argmax()])
    o['dif_rms_equivalente_pct'] = 100 * np.sqrt(((efe - ean) ** 2).mean() / (ean ** 2).mean())
    s2, t2, r2 = ana(t, B['rew'])
    o['ana_eq_fibra_externa_vectorial'] = np.sqrt(s2 ** 2 + 3 * (t2 ** 2 + r2 ** 2)).max()
    o['informe_VMw'] = B['VMw']
    # --- tubo a z = 150
    zt = 150.
    C2 = Campo(datos, lambda c: abs(c[:, 2] - zt) < 25, 6.)
    f2, F2, M2, A2, _ = seccion(C2, (ri + ro) / 2 + (ro - ri) / 2 * g, np.full(8, zt), gw * (ro - ri) / 2, (0, 1), 72)
    M2 = (M2 - np.cross([0, 0, zt], F2)) / 1e3
    Mt = np.array([B['MD2x'] - B['Fry'] * (270 - zt) / 1e3, B['MD2y'] + B['Frx'] * (270 - zt) / 1e3, B['Mz']])
    o.update(F_tubo=F2.tolist(), M_tubo=M2.tolist(), M_tubo_cargas=Mt.tolist())
    th = np.radians(np.arange(0, 360, 2.))
    v2 = vm(C2.en(np.c_[101.45 * np.cos(th), 101.45 * np.sin(th), np.full(len(th), zt)]))
    sa = (Mt[0] * np.sin(th) - Mt[1] * np.cos(th)) * 1e3 * ro / (B['Jtub'] / 2) - B['Fz'] / B['Atub']
    ta = Mt[2] * 1e3 * ro / B['Jtub'] + 2 * (-Fa[0] * np.sin(th) + Fa[1] * np.cos(th)) / B['Atub']
    o.update(tubo_vm_fem=np.nanmax(v2), tubo_vm_ana=eq(sa, ta).max())
    o['tubo_dif_pct'] = 100 * (o['tubo_vm_fem'] / o['tubo_vm_ana'] - 1)
    return o, np.c_[np.degrees(t), rad, tan, axi, efe, *ana(t, rr), ean]


if __name__ == '__main__':
    o, tabla = analisis(sys.argv[1])
    o = {k: (v if isinstance(v, list) else float(v)) for k, v in o.items()}
    for k, v in o.items():
        print('%-32s' % k, np.round(v, 4).tolist())
    if len(sys.argv) > 2:
        json.dump(o, open(os.path.join(HERE, sys.argv[2]), 'w'), indent=1)
        np.savetxt(os.path.join(HERE, sys.argv[2].replace('.json', '.csv')), tabla, delimiter=';', fmt='%.5f', comments='',
                   header='angulo;rad_fem;tan_fem;axi_fem;eq_fem;axi_ana;tan_ana;rad_ana;eq_ana')
