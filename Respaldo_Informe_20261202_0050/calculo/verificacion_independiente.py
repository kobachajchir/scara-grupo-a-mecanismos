# -*- coding: utf-8 -*-
"""Recalculo independiente: no importa motor.py. Dinamica por derivada numerica y resto escrito de nuevo desde las fuentes.
Compara contra resultados.json y contra las tablas del Grupo A."""
import json, os
import numpy as np
from math import *
b = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resultados.json')))['base']
res = []


def c(n, x, k, tol=2e-4):
    ok = abs(x - b[k]) <= tol * max(1e-9, abs(x))
    res.append(ok)
    print(f"{'OK ' if ok else 'MAL'} {n:38s} indep={x:.6g}  informe={b[k]:.6g}")


g, kg = 9.81, 9.80665
L1, L2 = .475, .275
m1, m2, mp = 16.6 * L1, 11.5 * L2, 5.
w1, w2, al = radians(290), radians(315), -3 * radians(950)
f1, f2 = radians(80), radians(97.5)


def X(t):
    a, d = f1 + w1 * t + al * t * t / 2, f2 + w2 * t + al * t * t / 2
    e, u = np.array([cos(a), sin(a)]), np.array([cos(d), sin(d)])
    return L1 / 2 * e, L1 * e + L2 / 2 * u, L1 * e + L2 * u, L1 * e


h = 1e-4
A = [(p - 2 * q + r) / h ** 2 for p, q, r in zip(X(h), X(0), X(-h))]
F = [-m * a for m, a in zip((m1, m2, mp), A)]
T = sum(F)
cr = lambda p, q: p[0] * q[1] - p[1] * q[0]
R = X(0)
I1, I2 = m1 * L1 ** 2 / 12, m2 * L2 ** 2 / 12
Mtot = sum(cr(r, f) for r, f in zip(R, F)) - (I1 + I2) * al
c('F_R (derivada numerica)', hypot(*T), 'Frv', 1e-3)
c('F_Rx', T[0], 'Frx', 1e-3)
c('F_Ry', T[1], 'Fry', 1e-3)
print('    Mz con centrifuga', round(Mtot, 2), '= Mz + Mzc =', round(b['Mz'] + b['Mzc'], 2))
d = [hypot(*r) for r in R[:3]]
It = I1 + I2 + m1 * d[0] ** 2 + m2 * d[1] ** 2 + mp * d[2] ** 2
Mz = It * -al
c('Mz', Mz, 'Mz')
Fh = -al * (m1 * d[0] + m2 * d[1] + mp * d[2])
c('Fh', Fh, 'Fh')
Mv = g * (m1 * d[0] + m2 * d[1] + mp * d[2])
c('Mv', Mv, 'Mv')
Mb = Mv + Fh * .150
c('Mfb (h = 150 mm)', Mb, 'Mb')
FR, Fz = hypot(*T), g * (m1 + m2 + mp)
ro = 50 + 6 * .707
J, Aw = pi / 2 * (ro ** 4 - 50 ** 4), pi * (ro ** 2 - 2500)
s, t = Mb * 1e3 * ro / (J / 2) + Fz / Aw, Mz * 1e3 * ro / J + FR / Aw
vm = sqrt(s * s + 3 * t * t)
c('Von Mises cordon', vm, 'VMw', 1e-3)
c('n ZAC brida', .6 * 33 * kg / vm, 'nZ45', 1e-3)
Vb = Mz * 1e3 / 450 + FR / 6
c('n agujero', 33 * kg / ((2 + (19 / 30) ** 3) * Vb / (19 * 25)), 'nag', 1e-3)
for k, M, L, S, E, sr, sf, sp in (('1', Mv + Fh * .175, 42, 17, 20500, 1220, 1100, 970), ('2', Mv, 22, 16, 19500, 800, 640, 580)):
    W = 2 * M * 1e3 / 450 / kg
    tg = tan(pi / 6)
    Kx = pi * 19500 * 10 * tg / log((L * tg + S - 10) * (S + 10) / ((L * tg + S + 10) * (S - 10)))
    r = 58 * E / L / (Kx / 2)
    c('D%s r' % k, r, 'jr' + k)
    c('D%s Pi' % k, W * (.3 + 1 / (1 + r)), 'jPi' + k)
    c('D%s Preq' % k, (Mz * 1e3 / 75 + FR) / .9 / kg + W / (1 + r), 'jPr' + k, 1e-3)
    WT = W * r / (1 + r)
    c('D%s n est' % k, sp / kg * 58 / (500 + WT), 'jnea' + k)
    se = 4.51 * sr ** -.265 * .85 * 1.02 * .753 * .5 * sr / kg
    sa, sm = WT / 116, (500 + WT / 2) / 58
    ad = se / (1 + se / (sf / kg) * sm / sa / 3) + sf / kg / (1 + sf / kg / se * sa / sm * 3)
    c('D%s n fatiga rosca' % k, ad / (sa + sm), 'jnfkra' + k)
R1 = (Fh * 100 + Mv * 1e3) / 40
c('32007X Lh10', (46500 / R1) ** (10 / 3) * 1e6 / 60 / (w1 * 30 / pi), 'LhA', 1e-3)
S2 = (m2 * L2 / 2 + mp * L2) * L1
Ia = m2 * L2 ** 2 / 3 + mp * L2 ** 2
T2 = (Ia + S2 * cos(f2 - f1)) * -al
c('Mt A2 emergencia', T2, 'T2')
Rp = 30 * 9.525 / pi / 2
Ft = T2 * 1e3 / Rp
c('Ft correa', Ft, 'Fte')
c('n correa L emergencia', 218 / Ft, 'nce')
RA = -al * (m2 * d[1] + mp * d[2]) / 2 + g * (m2 * L2 / 2 + mp * L2) * 1e3 / 20 + Ft * 55 / 20
c('7204B FS con correa', 7650 / RA, 'FSBc')
f1_ = Mz * 1e3 / 6 / 39
Es = 20500 * kg / 2 / (1 - .29 ** 2)
sH = sqrt(f1_ / cos(radians(20)) / 28 / pi * Es * (1 / 13 + 1 / 26) / sin(radians(20)))
c('n contacto solar', (2.22 * 400 + 200) / sH, 'nHspe')
c('n flexion solar', (.533 * 400 + 88.3) / (f1_ / (28 * 2 * .261)), 'nFse')
c('n chaveta a', 33 * kg / (2 * Mz * 1e3 / 30 / (2.5 * 42)), 'nska')
E, G, Al = 20500 * kg, 20500 * kg / 2.58, 7200 * kg
Ix = m1 * L1 ** 2 / 3 + m2 * L2 ** 2 / 12 + m2 * .6125 ** 2 + mp * .75 ** 2
T2x = (Ia + S2) * -al
C = b['C']
Lr = sqrt(C ** 2 - (Rp - Rp / 2) ** 2)
print('    largo de correa recompuesto', round(2 * Lr + pi * (Rp + Rp / 2) + 2 * asin((Rp / 2) / C) * Rp / 2, 2), '(debe dar 571,5)')
cc = T2x * 1e3 / Rp * Lr / (29500 * 4.4482216) / Rp * 275
c('flecha por correa', cc, 'ccor', 1e-3)
c('flecha por torsion A1', Ix * -al * 1e3 * 150 / (G * pi * 35 ** 4 / 32) * 750, 'cA1')
k1, k2 = G * pi * 35 ** 4 / 32 / 150 / 1e3, b['k2']
w = np.linalg.eigvals(np.linalg.solve(np.array([[Ix, Ia + S2], [Ia + S2, Ia]]), np.diag([k1, k2])))
c('f XY acoplada', sqrt(min(w.real)) / 2 / pi, 'fXY1')
ah = hypot(w1 ** 2 * L1 + w2 ** 2 * L2, -al * .75)
c('n BNS 2525', 210 / (5 * ah * .25), 'nM25')
th = radians(12) + atan(.1)
c('Nh', 320 / tan(th), 'Nh')
N = .99 * 320 * (1 / tan(th) - .1)
c('S agarre', .3 * N / hypot(3 * ah, 3 * 13.81), 'Sreal')
c('presion', (1.01 * 640 + 1.1 * 56.6 * 6.1 + 60) / (.95 * pi / 4 * (2500 - 256)) * 10, 'preq')
print('\nRESULTADO: %d de %d coinciden' % (sum(res), len(res)))
