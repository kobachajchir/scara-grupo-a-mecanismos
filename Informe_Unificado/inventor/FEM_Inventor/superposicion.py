# -*- coding: utf-8 -*-
"""Precarga distinta de 500 kgf SIN volver a correr Inventor: el modelo es lineal, entonces
    sigma(Pa) = sigma(500, nativa) + sigma(incremento de precarga)
El incremento se resuelve sobre la MISMA malla de Inventor con elementos T10. Antes se reproduce el caso nativo de 500 kgf completo para medir el error.
No reemplaza a la corrida nativa. Usar el Python con scipy y pyamg."""
import json
import os
import sys
import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import cg
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import leer_fem_inventor as L
import fuerzas_nodales as N
B = N.B
KGF = 9.80665
E, NU = 19500 * KGF, .29
MU, LA = E / 2 / (1 + NU), E * NU / (1 + NU) / (1 - 2 * NU)
DL, ORD = N.DL, N.ORD


def gradientes(X, T, l):
    dN = np.vstack([(4 * l[i] - 1) * DL[i] for i in range(4)] + [4 * (l[i] * DL[j] + l[j] * DL[i]) for i, j in ORD])
    J = np.einsum('ni,enj->eij', dN, X[T])
    return np.linalg.solve(J, np.broadcast_to(dN.T, (len(T), 3, 10))), np.abs(np.linalg.det(J))


def rigidez(X, T, bloque=20000):
    n = 3 * len(X)
    K = sp.csr_matrix((n, n))
    a, b = .5854101966249685, .1381966011250105
    for k0 in range(0, len(T), bloque):
        t = T[k0:k0 + bloque]
        Ke = np.zeros((len(t), 30, 30))
        for q in range(4):
            l = np.full(4, b)
            l[q] = a
            g, det = gradientes(X, t, l)                 # (e,3,10)
            w = det / 24
            Bm = np.zeros((len(t), 6, 30))
            for i in range(10):
                x, y, z = g[:, 0, i], g[:, 1, i], g[:, 2, i]
                c = 3 * i
                Bm[:, 0, c], Bm[:, 1, c + 1], Bm[:, 2, c + 2] = x, y, z
                Bm[:, 3, c], Bm[:, 3, c + 1] = y, x
                Bm[:, 4, c + 1], Bm[:, 4, c + 2] = z, y
                Bm[:, 5, c], Bm[:, 5, c + 2] = z, x
            D = np.diag([2 * MU] * 3 + [MU] * 3).astype(float)
            D[:3, :3] += LA
            Ke += np.einsum('eai,ab,ebj,e->eij', Bm, D, Bm, w, optimize=True)
        gl = (3 * t[:, :, None] + np.arange(3)).reshape(len(t), 30)
        K = K + sp.coo_matrix((Ke.ravel(), (np.repeat(gl, 30, 1).ravel(), np.tile(gl, (1, 30)).ravel())), shape=(n, n)).tocsr()
    return K


def caras(X, T, sel):
    o = []
    for a, b, c, m, n, p in ((0, 1, 2, 4, 5, 6), (0, 1, 3, 4, 8, 7), (1, 2, 3, 5, 9, 8), (0, 2, 3, 6, 9, 7)):
        ok = sel(X[T[:, [a, b, c]]])
        o.append(T[ok][:, [a, b, c, m, n, p]])
    return np.vstack(o)


def carga(X, C, F, M=None, ref=None):
    """Traccion uniforme + variacion lineal en las caras C. Regla de 3 puntos medios: exacta para esta traccion con T6 plano."""
    P = X[C[:, :3]]
    A = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2
    med = C[:, 3:].ravel()
    w = np.repeat(A / 3, 3)
    xm = X[med]
    cen = (xm * w[:, None]).sum(0) / w.sum()
    t = np.tile(np.asarray(F, float) / w.sum(), (len(med), 1))
    if M is not None:
        d = xm - cen
        In = np.einsum('i,ij,ik->jk', w, d, d)
        W = np.linalg.solve(np.trace(In) * np.eye(3) - In, np.asarray(M, float) - np.cross(cen - ref, F))
        t = t + np.cross(W, d)
    f = np.zeros((len(X), 3))
    np.add.at(f, med, t * w[:, None])
    return f


def tensiones(X, T, U):
    """Tension nodal promediada, del mismo modo que la informa Inventor."""
    S, n = np.zeros((len(X), 6)), np.zeros(len(X))
    V = np.vstack([np.eye(4)] + [(np.eye(4)[i] + np.eye(4)[j]) / 2 for i, j in ORD])
    for k in range(10):
        g, det = gradientes(X, T, V[k])
        G = np.einsum('ein,enj->eij', g, U[T])
        e = (G + G.transpose(0, 2, 1)) / 2
        s = 2 * MU * e + LA * np.trace(e, axis1=1, axis2=2)[:, None, None] * np.eye(3)
        np.add.at(S, T[:, k], np.stack([s[:, 0, 0], s[:, 1, 1], s[:, 2, 2], s[:, 0, 1], s[:, 1, 2], s[:, 0, 2]], 1))
        np.add.at(n, T[:, k], 1)
    return S / n[:, None]


def resolver(K, f, libre, ml):
    x = np.zeros(K.shape[0])
    A, b = ml[0], f.ravel()[libre]
    y, info = cg(A, b, rtol=1e-8, maxiter=2000, M=ml[1])
    print('  cg', info, 'residuo', np.linalg.norm(A @ y - b) / np.linalg.norm(b), flush=True)
    x[libre] = y
    return x.reshape(-1, 3)


def main(carpeta):
    import pyamg
    X, T, S, U, _ = L.leer(carpeta)
    print(len(X), len(T), flush=True)
    K = rigidez(X, T)
    libre = np.repeat(X[:, 2] > 1e-6, 3)
    A = K[libre][:, libre].tocsr()
    nod = X[X[:, 2] > 1e-6]
    c = nod - nod.mean(0)
    Z = np.zeros((3 * len(nod), 6))
    for i in range(3):
        Z[i::3, i] = 1
    Z[0::3, 3], Z[1::3, 3] = -c[:, 1], c[:, 0]
    Z[1::3, 4], Z[2::3, 4] = -c[:, 2], c[:, 1]
    Z[0::3, 5], Z[2::3, 5] = c[:, 2], -c[:, 0]
    ml = pyamg.smoothed_aggregation_solver(A.tobsr((3, 3)), B=Z, max_coarse=500, strength=('symmetric', {'theta': .05}))
    pre = (A, ml.aspreconditioner())
    print('amg listo', flush=True)
    ar = []
    for i in range(1, 7):
        x, y = B['D1_%d_x' % i], B['D1_%d_y' % i]
        ar.append(caras(X, T, lambda P: (abs(P[..., 2] - 27) < 1e-4).all(1) & (np.hypot(P[..., 0] - x, P[..., 1] - y) < 11).all(1)))
    pie = caras(X, T, lambda P: (abs(P[..., 2] - 28) < 1e-4).all(1))
    inc = sum(carga(X, a, [0, 0, -1000.]) for a in ar)
    f5 = sum(carga(X, a, [0, 0, -(500 * KGF + B['jr1'] / (1 + B['jr1']) * B['D1_%d_w' % i])]) for i, a in enumerate(ar, 1))
    f5 = f5 + carga(X, pie, [B['Frx'], B['Fry'], -B['Fz']], 1e3 * np.array([B['Mvx'] - B['Fry'] * .286, B['Mvy'] + B['Frx'] * .286, B['Mz']]), np.array([0, 0, 28.]))
    U5 = resolver(K, f5, libre, pre)
    U1 = resolver(K, inc, libre, pre)
    S5, S1 = tensiones(X, T, U5), tensiones(X, T, U1)
    return X, T, S, U, U5, U1, S5, S1


if __name__ == '__main__':
    X, T, S, U, U5, U1, S5, S1 = main(sys.argv[1])
    np.savez_compressed(sys.argv[2], S=S, S5=S5, S1=S1, U1=U1)
    r = np.linalg.norm(U5 - U) / np.linalg.norm(U)
    print('desplazamientos: diferencia relativa con la nativa %.3f %%' % (100 * r))
