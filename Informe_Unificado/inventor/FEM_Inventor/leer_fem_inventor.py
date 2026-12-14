# -*- coding: utf-8 -*-
"""Lector de los binarios .fmsh/.fres que guarda Analisis de tension de Inventor 2027 (formato deducido, se valida por equilibrio).
Devuelve nodos [mm], tetraedros de 10 nodos, tension nodal [MPa] y desplazamiento [mm]."""
import glob
import os
import struct
import numpy as np


def leer(carpeta):
    ult = lambda e: max(glob.glob(os.path.join(carpeta, '*' + e)), key=os.path.getmtime)
    m, r = open(ult('.fmsh'), 'rb').read(), open(ult('.fres'), 'rb').read()
    nc, npt, ned, nf, ne = struct.unpack_from('<5i', m, 0x52)
    o, P = 0x92, np.zeros((nc, 3))
    for i in range(nc):
        P[i] = struct.unpack_from('<3d', m, o)
        o += 41 + {1: 8, 2: 16}.get(m[o + 36], 0)
    Q = np.frombuffer(m, dtype=np.dtype([('x', '<f8', 3), ('id', '<i4')]), count=npt, offset=o)['x']
    o += 28 * npt
    E, X = np.zeros((ned, 2), int), np.zeros((ned, 3))
    for i in range(ned):
        b, q = m[o], o + 9
        E[i] = struct.unpack_from('<2i', m, o + 1)
        X[i] = P[E[i] - 1].mean(0)
        if b == 1:
            X[i] = Q[struct.unpack_from('<3i', m, q)[1] - nc - 1]
            q += 12
        o = q + 18 + {1: 16, 2: 32}.get(m[q + 13], 0)
    E -= 1
    F = np.zeros((nf, 3), int)
    for i in range(nf):
        F[i] = struct.unpack_from('<3i', m, o + 1)
        o += 37 if m[o] else 33
    o += 4
    T = np.frombuffer(m, dtype=np.dtype([('f', '<i4', 4), ('r', '<i4', 3)]), count=ne, offset=o)['f']
    F, T = np.abs(F) - 1, np.abs(T) - 1
    edges = np.sort(F[T].reshape(ne, 12), axis=1)[:, ::2]          # cada arista aparece en dos caras
    assert (np.sort(F[T].reshape(ne, 12), axis=1)[:, 1::2] == edges).all()
    ev = E[edges]                                                  # (ne, 6, 2) vertices
    cor = np.sort(ev.reshape(ne, 12), axis=1)[:, ::3]
    assert (np.diff(cor, axis=1) > 0).all()
    tet = np.zeros((ne, 10), int)
    tet[:, :4] = cor
    key = np.sort(ev, axis=2)
    for j, (a, b) in enumerate(((0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3))):
        hit = (key[:, :, 0] == cor[:, [a]]) & (key[:, :, 1] == cor[:, [b]])
        assert hit.any(1).all()
        tet[:, 4 + j] = nc + edges[np.arange(ne), hit.argmax(1)]
    nn = nc + ned
    n_res = struct.unpack_from('<i', r, 0x82)[0]
    assert n_res == nn, (n_res, nn)
    A = np.frombuffer(r, dtype='<f4', count=40 * nc, offset=0x86)
    B = np.frombuffer(r, dtype='<f4', count=41 * ned, offset=0x86 + 160 * nc).reshape(ned, 41)[:, 1:]   # nodos medios: registro de 164 bytes
    R = np.vstack([A.reshape(nc, 40), B])
    # orden en el archivo: xx, xy, xz, yy, yz, zz -> se devuelve xx, yy, zz, xy, yz, xz
    return np.vstack([P, X]) * 1e3, tet, R[:, [0, 3, 5, 1, 4, 2]].astype(float) / 1e6, R[:, 6:9].astype(float) * 1e3, R


if __name__ == '__main__':
    import sys
    X, T, S, U, R = leer(sys.argv[1])
    np.set_printoptions(linewidth=200, precision=4)
    print(X.shape, T.shape, X.min(0), X.max(0))
    print('U max', np.linalg.norm(U, axis=1).max(), ' U en z=15:', np.abs(U[np.abs(X[:, 2] - 15) < 1e-3]).max())
    c = X[T[:, 0]]
    v = np.einsum('ij,ij->i', np.cross(X[T[:, 1]] - c, X[T[:, 2]] - c), X[T[:, 3]] - c) / 6
    print('volumen', np.abs(v).sum())
    print('S max abs por columna', np.abs(S).max(0))
