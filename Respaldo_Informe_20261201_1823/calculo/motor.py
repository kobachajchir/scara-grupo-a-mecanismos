# -*- coding: utf-8 -*-
"""Motor de calculo unico del Proyecto Integrador SCARA - Grupo A.
Todo numero del informe sale de aca: ningun resultado se tipea a mano en el LaTeX.
Unidades internas: N, mm, MPa, salvo que el nombre o el comentario digan otra cosa (momentos de Etapa 1 en N.m)."""
import json, os, sys
from math import *
from pathlib import Path
G9 = 9.81
KGF = 9.80665
LBF = 4.4482216
COLUMNA = json.loads((Path(__file__).resolve().parents[1] / 'inventor/geometria_columna.json').read_text(encoding='utf-8'))


def grupo_pernos(radius, count, fx, fy, fz, mx, my, mz):
    """W and V per position, with tension positive and moments in N·m."""
    second_moment = count * radius ** 2 / 2
    polar_moment = count * radius ** 2
    bolts = []
    for index in range(count):
        angle = 2 * pi * index / count
        x, y = radius * cos(angle), radius * sin(angle)
        w = -fz / count + 1000 * (mx * y - my * x) / second_moment
        vx = fx / count - 1000 * mz * y / polar_moment
        vy = fy / count + 1000 * mz * x / polar_moment
        bolts.append({'index': index + 1, 'x': x, 'y': y, 'w': w,
                      'vx': vx, 'vy': vy, 'v': hypot(vx, vy)})
    return bolts


def calcular(m_zg=2.0, d_A1=35.0, E_correa=29500 * LBF, h_tubo=None, Ta=218.0, fe=3., pose=(80, 97.5), rel2=True, mu=.15, cl88=(800, 640, 580), dA2=25.,
             Pa=500., ro_al=2.70, ro_ac=7.85, P7204=(110., 30.), acopl=True,
             belt=(9.525, 15, 30, 571.5)):
    v = {}
    put = v.__setitem__
    # ---------------------------------------------------------------- ETAPA 1
    v.update(m_carga=3.0, m_zg=m_zg)
    L1 = v['L1'] = (750 + 200) / 2
    L2 = v['L2'] = (750 - 200) / 2
    m1 = v['m1'] = 16.6 * L1 / 1000
    m2 = v['m2'] = 11.5 * L2 / 1000
    mp = v['mp'] = 3 + m_zg
    w1 = v['w1'] = radians(290)
    w2_input = radians(315)
    w2 = v['w2'] = w1 + w2_input if rel2 else w2_input
    w2_rel = v['w2rel'] = w2 - w1
    an = v['an'] = radians(950)
    ae = v['ae'] = fe * an
    v['vTCP'] = w1 * L1 / 1e3 + w2 * L2 / 1e3
    v['n1'] = w1 * 30 / pi
    v['n2abs'] = w2 * 30 / pi
    v['n2'] = abs(w2_rel) * 30 / pi
    p1, p2 = radians(pose[0]), radians(pose[1])
    cphi = cos(p2 - p1)
    sphi = sin(p2 - p1)
    v['phi1r'], v['phi2r'] = p1, p2
    e1 = (cos(p1), sin(p1))
    e2 = (cos(p2), sin(p2))
    P2 = (L1 * e1[0], L1 * e1[1])
    G1 = (P2[0] / 2, P2[1] / 2)
    G2 = (P2[0] + L2 / 2 * e2[0], P2[1] + L2 / 2 * e2[1])
    P = (P2[0] + L2 * e2[0], P2[1] + L2 * e2[1])
    for n, q in (('P2', P2), ('G1', G1), ('G2', G2), ('P', P)):
        v[n + 'x'], v[n + 'y'] = q
    d1 = v['d1'] = hypot(*G1)
    d2 = v['d2'] = hypot(*G2)
    dp = v['dp'] = hypot(*P)
    v['I1cm'] = m1 * (L1 / 1e3) ** 2 / 12
    v['I1st'] = m1 * (d1 / 1e3) ** 2
    I1 = v['I1'] = v['I1cm'] + v['I1st']
    v['I2cm'] = m2 * (L2 / 1e3) ** 2 / 12
    v['I2st'] = m2 * (d2 / 1e3) ** 2
    I2 = v['I2'] = v['I2cm'] + v['I2st']
    Ip = v['Ip'] = mp * (dp / 1e3) ** 2
    It = v['It'] = I1 + I2 + Ip
    v['pctIp'] = 100 * Ip / It
    v['Mn'] = It * an
    Mz = v['Mz'] = It * ae
    # suma vectorial en planta. Inercia tangencial (alfa igual en ambos eslabones) y centrifuga (w absolutas)
    Ft, Fc, esc = [0, 0], [0, 0], 0
    for m, q, k in ((m1, G1, '1'), (m2, G2, '2'), (mp, P, 'p')):
        ft = (-m * ae * q[1] / 1e3, m * ae * q[0] / 1e3)
        if k == '1':
            ac = (w1 ** 2 * q[0] / 1e3, w1 ** 2 * q[1] / 1e3)
        else:
            l = L2 / 2 if k == '2' else L2
            ac = (w1 ** 2 * P2[0] / 1e3 + w2 ** 2 * l * e2[0] / 1e3, w1 ** 2 * P2[1] / 1e3 + w2 ** 2 * l * e2[1] / 1e3)
        fc = (m * ac[0], m * ac[1])
        put('Ft' + k, hypot(*ft))
        v['Ft' + k + 'x'], v['Ft' + k + 'y'] = ft
        put('Fc' + k, hypot(*fc))
        v['Fc' + k + 'x'], v['Fc' + k + 'y'] = fc
        esc += hypot(*ft)
        Ft = [Ft[0] + ft[0], Ft[1] + ft[1]]
        Fc = [Fc[0] + fc[0], Fc[1] + fc[1]]
    v['Ftx'], v['Fty'] = Ft
    v['Ftv'] = hypot(*Ft)
    v['Fcx'], v['Fcy'] = Fc
    v['Fcv'] = hypot(*Fc)
    v['Frx'], v['Fry'] = Ft[0] + Fc[0], Ft[1] + Fc[1]
    v['Frv'] = hypot(v['Frx'], v['Fry'])
    Fh = v['Fh'] = esc
    v['difv'] = (1 - v['Ftv'] / esc) * 100
    v['difr'] = (v['Frv'] / esc - 1) * 100
    FR = v['Frv']
    v['Mzc'] = (m2 * L2 / 2 + mp * L2) * L1 / 1e6 * sphi * (w2 ** 2 - w1 ** 2)
    v['pMzc'] = v['Mzc'] / Mz * 100
    v['Mzt'] = Mz
    v['Mnt'] = v['Mn']
    v['Mn'] += v['Mzc']
    Mz = v['Mz'] = Mz + v['Mzc']
    v['angFt'] = degrees(atan2(Ft[1], Ft[0]))
    v['angFr'] = degrees(atan2(v['Fry'], v['Frx']))
    Fz = v['Fz'] = (m1 + m2 + mp) * G9
    v['Mvx'] = -(m1 * G1[1] + m2 * G2[1] + mp * P[1]) * G9 / 1e3
    v['Mvy'] = (m1 * G1[0] + m2 * G2[0] + mp * P[0]) * G9 / 1e3
    Mv = v['Mv'] = hypot(v['Mvx'], v['Mvy'])
    v['W1'], v['W2'], v['Wp'] = m1 * G9, m2 * G9, mp * G9
    v['Mv1'], v['Mv2'], v['Mvp'] = m1 * G9 * d1 / 1e3, m2 * G9 * d2 / 1e3, mp * G9 * dp / 1e3
    v['Mvvec'] = G9 * hypot(m1 * G1[0] + m2 * G2[0] + mp * P[0], m1 * G1[1] + m2 * G2[1] + mp * P[1]) / 1e3
    Ix = v['Ix'] = I1 + v['I2cm'] + m2 * ((L1 + L2 / 2) / 1e3) ** 2 + mp * .75 ** 2
    v['Mzx'] = Ix * ae
    v['Mvxt'] = G9 * (m1 * L1 / 2 + m2 * (L1 + L2 / 2) + mp * 750) / 1e3
    v['F1x'] = m1 * ae * L1 / 2e3
    v['F2x'] = m2 * ae * (L1 + L2 / 2) / 1e3
    v['Fpx'] = mp * ae * .75
    v['Fhx'] = v['F1x'] + v['F2x'] + v['Fpx']
    v['difx'] = (v['Mzx'] / v['Mzt'] - 1) * 100
    # ------------------------------------------------ estado de cargas en columna
    h = v['h'] = COLUMNA['largo_tubo_mm'] if h_tubo is None else h_tubo
    v['z_cordon'] = COLUMNA['espesor_fundacion_mm'] + COLUMNA['espesor_D1_mm']
    v['z_carga'] = v['z_cordon'] + h + COLUMNA['espesor_D2_mm']
    # F_R actua en el eje del brazo (Guia 4, p. 2): L_v sobre la cara inferior del rodamiento superior, que esta al ras de la caja
    v['B_rod'], v['e_caja'], v['Lv'] = 18., 17., 60.
    v['hF'] = v['Lv'] - v['B_rod'] + v['e_caja']
    v['z_F'] = v['z_carga'] + v['hF']
    lever = v['h_weld'] = v['hF'] + COLUMNA['espesor_D2_mm'] + h
    v['MFh'] = FR * lever / 1e3
    def bending_at(distance):
        return v['Mvx'] - v['Fry'] * distance / 1e3, v['Mvy'] + v['Frx'] * distance / 1e3

    v['Mbx'], v['Mby'] = bending_at(lever)
    Mb = v['Mb'] = hypot(v['Mbx'], v['Mby'])
    v['dif126'] = (Mb / 126 - 1) * 100
    v['hD1'] = lever + COLUMNA['espesor_D1_mm']
    v['MD1x'], v['MD1y'] = bending_at(v['hD1'])
    v['MD1'] = hypot(v['MD1x'], v['MD1y'])
    v['MD2x'], v['MD2y'] = bending_at(v['hF'])
    v['MD2'] = hypot(v['MD2x'], v['MD2y'])
    v['Mbsup'] = hypot(*bending_at(v['hF'] + COLUMNA['espesor_D2_mm']))
    v['Mb_cota'] = Mv + v['MFh']
    v['Mbort'] = hypot(Mv, v['MFh'])
    v['Mbcent'] = hypot(Mv + v['Fcv'] * h / 1e3, v['Ftv'] * h / 1e3)
    v['MbR'] = Mv + FR * h / 1e3
    v['Mb163'] = Mv + Fh * .163
    # ---------------------------------------------------------------- ETAPA 2
    a = v['aw'] = .707 * COLUMNA['cateto_cordon_mm']
    ri = v['rt_o'] = COLUMNA['diametro_exterior_tubo_mm'] / 2
    rt_i = v['rt_i'] = COLUMNA['diametro_interior_tubo_mm'] / 2
    re = v['rew'] = ri + a
    As = v['Aw'] = pi * (re ** 2 - ri ** 2)
    Jp = v['Jpw'] = pi * (re ** 4 - ri ** 4) / 2
    Jx = v['Jxw'] = Jp / 2
    v['tau_t'] = Mz * 1e3 * re / Jp
    v['tau_c'] = FR / As
    v['tauw'] = v['tau_t'] + v['tau_c']
    v['sig_f'] = Mb * 1e3 * re / Jx
    v['sig_a'] = Fz / As
    v['sigw'] = v['sig_f'] + v['sig_a']
    v['VMw'] = sqrt(v['sigw'] ** 2 + 3 * v['tauw'] ** 2)
    v['VMwA'] = sqrt((v['sig_f'] + v['sig_a']) ** 2 + 3 * (v['tau_t'] ** 2 + v['tau_c'] ** 2))
    v['VMwB'] = sqrt(v['sig_a'] ** 2 + 3 * (v['tau_t'] + v['tau_c']) ** 2)
    v['VMwAf'] = sqrt((v['sig_f'] + v['sig_a']) ** 2 + 3 * (v['tau_t'] ** 2 + (Fh / As) ** 2))
    v['sfb'] = 21 * KGF
    v['nZAC'] = v['sfb'] / v['VMw']
    v['sfb45'] = .6 * 33 * KGF
    v['nZ45'] = v['sfb45'] / v['VMw']
    v['sfe'] = 499.
    v['nMA'] = v['sfe'] / v['VMw']
    v['nMA400'] = 400 / v['VMw']
    v['VMwv'] = sqrt((Mv * 1e3 * re / Jx + v['sig_a']) ** 2 + 3 * v['tauw'] ** 2)
    At = v['Atub'] = pi * (ri ** 2 - rt_i ** 2)
    Jt = v['Jtub'] = pi * (ri ** 4 - rt_i ** 4) / 2
    v['tt'] = Mz * 1e3 * ri / Jt
    v['tct'] = FR / At
    v['stf'] = Mb * 1e3 * ri / (Jt / 2)
    v['sta'] = Fz / At
    v['st'] = v['stf'] + v['sta']
    v['VMt'] = sqrt(v['st'] ** 2 + 3 * (v['tt'] + v['tct']) ** 2)
    v['nt'] = v['sfb'] / v['VMt']
    v['devv'] = (1 - 5.01 / 6.464) * 100
    v['devt'] = abs(5.01 / v['VMt'] - 1) * 100
    v['sr20'] = 38 * KGF
    v['sepw'] = .9 * .5 * v['sr20']
    v['Kaw'] = 57.7 * v['sr20'] ** -.718
    v['Kew'] = .753
    v['dew'] = .370 * 2 * re
    v['Kbw'] = 1.24 * v['dew'] ** -.107
    v['sew'] = v['Kaw'] * v['Kbw'] * v['Kew'] * v['sepw']
    sa = v['sig_f'] / 2
    ta = v['tauw'] / 2
    v['sa_w'] = 2.7 * sqrt(sa ** 2 + 3 * ta ** 2)
    v['sm_w'] = 2.7 * sqrt((sa + v['sig_a']) ** 2 + 3 * ta ** 2)
    v['nfw'] = 1 / (v['sa_w'] / v['sew'] + v['sm_w'] / v['sfb'])
    v['nfw45'] = 1 / (v['sa_w'] / v['sew'] + v['sm_w'] / v['sfb45'])
    R = v['R_D1'] = COLUMNA['radio_pernos_D1_mm']
    R2_bolts = v['R_D2'] = COLUMNA['radio_pernos_D2_mm']
    N, dh, t = COLUMNA['cantidad_pernos'], COLUMNA['diametro_paso_perno_mm'], COLUMNA['espesor_D1_mm']
    edge = v['D1_borde'] = COLUMNA['diametro_brida_D1_mm'] / 2 - R
    w = v['D1_lig_ancho'] = 2 * edge
    loads = (
        grupo_pernos(R, N, v['Frx'], v['Fry'], Fz, v['MD1x'], v['MD1y'], Mz),
        grupo_pernos(R2_bolts, N, v['Frx'], v['Fry'], Fz, v['MD2x'], v['MD2y'], Mz),
    )
    for index, load in enumerate(loads, 1):
        for bolt in load:
            for component in ('x', 'y', 'w', 'vx', 'vy', 'v'):
                v[f'D{index}_{bolt["index"]}_{component}'] = bolt[component]
    v['VMzb'] = Mz * 1e3 / (N * R)
    v['VFhb'] = FR / N
    V = v['Vb'] = max(bolt['v'] for bolt in loads[0])
    v['Tb'] = max(bolt['w'] for bolt in loads[0])
    v['D1_W_envolvente'] = 2 * v['MD1'] * 1e3 / (N * R)
    v['Anet'] = (w - dh) * t
    v['dw'] = dh / w
    v['hbw'] = edge / w
    assert abs(v['dw'] - .275) < 1e-9 and abs(v['hbw'] - .5) < 1e-9, 'releer K_t en Shigley Fig. A-15-12'
    v['Kth'] = 4.35                 # lectura de Shigley Fig. A-15-12 (d/w = 0,275; h/w = 0,50)
    v['khol'] = 1.5                 # holgura M10 en 11 mm: la misma figura pide aumentar 35 a 50 %
    v['snom'] = V / v['Anet']
    v['smax0'] = v['Kth'] * v['snom']
    v['smax'] = v['khol'] * v['smax0']
    v['sapl'] = V / (dh * t)
    v['sf45'] = 33 * KGF
    v['nag'] = v['sf45'] / v['smax']
    v['nag0'] = v['sf45'] / v['smax0']
    v['napl'] = v['sf45'] / v['sapl']
    v['stb'] = v['Tb'] / 58
    v['tab'] = V / 58
    v['VMb'] = sqrt(v['stb'] ** 2 + 3 * v['tab'] ** 2)
    v['nb'] = 970 / v['VMb']
    # ---------------------------------------------------------------- ETAPA 3
    de, p = 10., 1.5
    dm = v['dm'] = de - 3 * sqrt(3) / 8 * p
    ph = v['phh'] = atan(p / (pi * dm))
    v['phhg'] = degrees(ph)
    ar = radians(30)
    x, A_ = .3, 58.
    datos = (('1', 17., 15 + 25 + 2., v['MD1'], 20500., 1220 / KGF, 1100 / KGF, 970 / KGF),
             ('2', 16., 7 + 13 + 2., v['MD2'], 19500., cl88[0] / KGF, cl88[1] / KGF, cl88[2] / KGF))
    ms = v['kap'] = (cos(ar) * sin(ph) + mu * cos(ph)) / (cos(ar) * cos(ph) - mu * sin(ph))
    for (k, S, L, M, ET, sr, sf, Sp), radius, bolt_loads in zip(datos, (R, R2_bolts), loads):
        def q(n, val):
            v['j' + n + k] = val
        Ep, tg = 19500., tan(radians(30))
        W = max(0., max(bolt['w'] for bolt in bolt_loads)) / KGF
        tc = L / 2
        Kc = pi * Ep * de * tg / log(((2 * tc * tg + S - de) * (S + de)) / ((2 * tc * tg + S + de) * (S - de)))
        KP, KT = Kc / 2, A_ * ET / L
        KS, r = KT + KP, KT / KP
        Pi, WT, WP = W * (x + 1 / (1 + r)), W * r / (1 + r), W / (1 + r)
        Pf = max(bolt['v'] for bolt in bolt_loads) / (mu * KGF)
        required = [
            (max(0., bolt['w']) / (1 + r) + bolt['v'] / mu) / KGF
            for bolt in bolt_loads
        ]
        P_required = max(max(required), Pi)
        W_bound = max(0., 2 * M * 1000 / (N * radius) - Fz / N)
        V_bound = (FR + Mz * 1000 / radius) / N
        P_bound = max(W_bound * (x + 1 / (1 + r)),
                      W_bound / (1 + r) + V_bound / mu) / KGF
        slip_factor = min(
            mu * (Pa * KGF - max(0., bolt['w']) / (1 + r)) / bolt['v']
            for bolt in bolt_loads if bolt['v'] > 0
        )
        for n, val in (('S', S), ('L', L), ('tc', tc), ('Mj', M), ('ET', ET), ('sr', sr), ('sf', sf), ('Sp', Sp), ('Wj', W), ('Kc', Kc), ('KP', KP),
                       ('KT', KT), ('KS', KS), ('r', r), ('Pi', Pi), ('WT', WT), ('WP', WP), ('Pf', Pf), ('Pr', P_required), ('Pa', Pa), ('nfr', slip_factor),
                       ('iper', required.index(max(required)) + 1), ('R', radius), ('Penv', P_bound),
                       ('Mri', Pi * mu * N * radius), ('Mra', Pa * mu * N * radius), ('dl', W / KS)):
            q(n, val)
        e_, i_ = S / 2, de / 2
        mc = mu * 2 / 3 * (e_ ** 3 - i_ ** 3) / (e_ ** 2 - i_ ** 2)
        q('rmc', mc / mu)
        Ka = 4.51 * (sr * KGF) ** -.265
        sep = .5 * sr if sr < 140 else 70.
        se = Ka * .85 * 1.020 * .753 * sep
        q('Ka', Ka), q('sep', sep), q('se', se)
        for s, PP in (('i', Pi), ('a', Pa)):
            PT = PP + WT
            sga, sgm = WT / (2 * A_), (PP + WT / 2) / A_
            for n, val in (('PT', PT), ('PP', PP - WP), ('Ws', PP * (1 + r)), ('dT', PP / KT), ('dP', PP / KP), ('dS', PP * (1 + r) / KS), ('Fr', PP * mu * N),
                           ('FrP', (PP - WP) * mu * N), ('Map', PP * dm / 2 * ms), ('Mtc', PP * mc), ('Mtt', PP * (dm / 2 * ms + mc)),
                           ('MttN', PP * (dm / 2 * ms + mc) * KGF / 1e3), ('sga', sga), ('sgm', sgm), ('nfr_', 1 / (3.0 * sga / se + sgm / sf)),
                           ('nfc_', 1 / (2.3 * sga / se + sgm / sf)), ('ne', Sp * A_ / PT), ('uso', PP / (Sp * A_) * 100)):
                q(n + s, val)
            for f, Kf in (('r', 3.0), ('c', 2.3)):      # Clase 3 p.11 y p.15, tal cual las da la catedra
                saa = se / (1 + se / sf * sgm / sga / Kf)
                sma = sf / (1 + sf / se * sga / sgm * Kf)
                q('saa' + f + s, saa), q('sma' + f + s, sma), q('sad' + f + s, saa + sma), q('nfk' + f + s, (saa + sma) / (sga + sgm))
    v['irrev'] = mu / cos(ar)
    v['tanphi'] = tan(ph)
    # ---------------------------------------------------------------- ETAPA 4
    Lv, Ls, La, Y = v['Lv'], 40., 20., 1.32
    reaction_x = (v['Frx'] * (Lv + Ls) + v['Mvy'] * 1e3) / Ls
    reaction_y = (v['Fry'] * (Lv + Ls) - v['Mvx'] * 1e3) / Ls
    R1 = v['R1'] = hypot(reaction_x, reaction_y)
    R2 = v['R2'] = hypot(reaction_x - v['Frx'], reaction_y - v['Fry'])
    v['FAY'], v['FBY'] = R1 / Y, R2 / Y
    v['dY'] = .5 * (R1 - R2) / Y
    FaA = v['FaA'] = .5 * R2 / Y + Fz
    v['eA'] = FaA / R1
    PA = v['PA'] = R1 if v['eA'] <= .45 else .4 * R1 + Y * FaA
    v['L10A'] = (46500 / PA) ** (10 / 3)
    v['LhA'] = v['L10A'] * 1e6 / (60 * v['n1'])
    v['P0A'] = R1 if v['eA'] <= 1 / (2 * .73) else .5 * R1 + .73 * FaA
    v['FSA'] = 58500 / v['P0A']
    v['R1vec'] = R1
    ft2x, ft2y = v['Ft2x'] + v['Ftpx'], v['Ft2y'] + v['Ftpy']
    fc2x, fc2y = v['Fc2x'] + v['Fcpx'], v['Fc2y'] + v['Fcpy']
    FrA2 = v['FrA2'] = hypot(ft2x + fc2x, ft2y + fc2y)
    v['FcA2'] = hypot(fc2x, fc2y)
    W_ = v['FaA2'] = (m2 + mp) * G9
    MfA2 = v['MfA2'] = G9 * (m2 * L2 / 2 + mp * L2) / 1e3
    offset = MfA2 * 1e3 / La
    def bearing_a(ft_fraction):
        return hypot((ft2x * ft_fraction + fc2x) / 2 + offset * e2[0],
                     (ft2y * ft_fraction + fc2y) / 2 + offset * e2[1])

    rA = v['RA2'] = bearing_a(1.)
    v['RB2'] = hypot((ft2x + fc2x) / 2 - offset * e2[0], (ft2y + fc2y) / 2 - offset * e2[1])
    v['RA2vec'] = rA
    I_A2 = v['IA2'] = m2 * (L2 / 1e3) ** 2 / 3 + mp * (L2 / 1e3) ** 2
    S2 = (m2 * L2 / 2 + mp * L2) * L1 / 1e6
    v['S2'] = S2
    v['cphi'] = cphi
    Icc = v['Icc'] = S2 * cphi if acopl else 0.
    v['T2s'], v['T2c'] = I_A2 * ae, Icc * ae
    T2 = v['T2'] = v['T2s'] + v['T2c']
    v['T2n'] = (I_A2 + Icc) * an
    v['T2cen'] = S2 * sphi * w1 ** 2
    extra_tangent = ae * (m2 * L2 / 2 + mp * L2) / 1000
    v['alternativa_alpha_F'] = hypot(v['Frx'] - extra_tangent * e2[1],
                                     v['Fry'] + extra_tangent * e2[0])
    v['alternativa_alpha_Mz'] = Mz + ae * (I_A2 + S2 * cphi)
    v['alternativa_alpha_T2'] = T2 + ae * I_A2
    T2x = v['T2x'] = (I_A2 + (S2 if acopl else 0.)) * ae
    v['rT2'] = T2 / v['T2s']
    xb = .25
    D_ = v['Db'] = (2 - xb ** (2 / 3)) ** 1.5 - xb
    v['WsB'] = 2 * sqrt(2) * P7204[0]
    v['Pr72'] = P7204[0]
    v['Pim'] = W_ / D_
    v['WAb'] = W_ * ((2 - xb ** (2 / 3)) ** 1.5 - 1) / D_
    v['WBb'] = W_ * (1 - xb) / D_
    v['FaAb'] = P7204[0] + v['WAb']
    v['eB'] = v['FaAb'] / rA
    v['PB'] = rA if v['eB'] <= 1.14 else .35 * rA + .57 * v['FaAb']
    v['L10B'] = (13400 / v['PB']) ** 3
    v['LhB'] = v['L10B'] * 1e6 / (60 * v['n2'])
    v['P0B'] = rA if v['eB'] <= 1.9 else .5 * rA + .26 * v['FaAb']
    v['FSB'] = 7650 / v['P0B']
    v['dib'] = v['WsB'] / P7204[1]
    # ---------------------------------------------------------------- ETAPA 5
    for n, z, s in (('s', 13, 1), ('p', 26, 1), ('c', 65, -1)):
        v['Dp' + n], v['De' + n], v['Di' + n] = 2. * z, 2. * z + s * 4., 2. * z - s * 2 * 1.16 * 2
    v['Rbs'] = 13 * cos(radians(20))
    v['Ris'] = v['Dis'] / 2
    v['Zmin'] = 2 / sin(radians(20)) ** 2
    v['xmin'] = 1 - 13 / v['Zmin']
    shift = v['x_gear_sun'] = .25
    v['x_gear_planet'] = v['x_gear_ring'] = -shift
    pressure = radians(20)
    ra_s, ra_p, ra_c = 2 * (7.5 + shift), 2 * (14 - shift), 2 * (31.5 - shift)
    rb_s, rb_p, rb_c = (r * cos(pressure) for r in (13, 26, 65))
    path_s = sqrt(ra_s ** 2 - rb_s ** 2)
    path_p = sqrt(ra_p ** 2 - rb_p ** 2)
    path_c = sqrt(ra_c ** 2 - rb_c ** 2)
    v['gear_ra_s'], v['gear_ra_p'], v['gear_ra_c'] = ra_s, ra_p, ra_c
    v['gear_eps_sp'] = (path_s + path_p - 39 * sin(pressure)) / (2 * pi * cos(pressure))
    v['gear_eps_pc'] = (path_p - path_c + 39 * sin(pressure)) / (2 * pi * cos(pressure))
    ro = [z * sin(radians(20)) for z in (13, 26, 65)]
    v['ros'], v['rop'], v['roc'] = ro
    Ee = v['Eeng'] = 20500 * KGF
    es = v['Eest'] = Ee / (2 * (1 - .29 ** 2))
    St, Sc = v['St'], v['Sc'] = .533 * 400 + 88.3, 2.22 * 400 + 200
    for s, M in (('e', Mz), ('n', v['Mn'])):
        Ms = v['Mts' + s] = M / 6
        v['Mcor' + s] = M - Ms
        f1 = v['f1' + s] = Ms * 1e3 / 39
        v['frad' + s] = f1 * tan(radians(20))
        v['f3' + s] = 2 * f1
        Fn = v['Fn' + s] = f1 / cos(radians(20))
        v['sLs' + s], v['sLp' + s] = f1 / (56 * .261), f1 / (56 * .346)
        v['sHsp' + s] = sqrt(Fn / 28 * es / pi * (1 / ro[0] + 1 / ro[1]))
        v['sHpc' + s] = sqrt(Fn / 28 * es / pi * (1 / ro[1] - 1 / ro[2]))
        v['nHsp' + s], v['nHpc' + s], v['nFs' + s], v['nFp' + s] = Sc / v['sHsp' + s], Sc / v['sHpc' + s], St / v['sLs' + s], St / v['sLp' + s]
        v['Pot' + s] = M * w1
        v['Tart' + s] = 1.15 * M
        v['Tmot' + s] = 1.15 * M / (6 * .95)
    v['gear_w_min'] = 56 * (1.5 / v['nHspe']) ** 2
    v['ws'] = 6 * w1
    v['ns'] = v['ws'] * 30 / pi
    v['wp'] = 13 / 52 * v['ws']
    v['np'] = v['wp'] * 30 / pi
    v['Irefl'] = It / 36
    v['Irot'] = v['Irefl'] / 10
    v['LhNA'] = (19500 / v['f3n']) ** (10 / 3) * 1e6 / (60 * v['np'])
    v['LhNAe'] = (19500 / v['f3e']) ** (10 / 3) * 1e6 / (60 * v['np'])
    v['FSNA'] = 25500 / v['f3e']
    for k, Mq, dq, bq, hq, Lq in (('a', Mz, 30., 8., 5., 50.), ('b', v['Mtse'], 20., 6., 4., 22.)):
        F = v['Fk' + k] = 2 * Mq * 1e3 / dq
        le = v['lk' + k] = Lq - bq
        v['tk' + k], v['sk' + k] = F / (bq * le), F / (hq / 2 * le)
        v['ntk' + k], v['nsk' + k] = .577 * v['sf45'] / v['tk' + k], v['sf45'] / v['sk' + k]
    v['tA1'] = 16 * Mz * 1e3 / (pi * 30 ** 3)
    pb, teeth_motor, teeth_a2, length = belt
    v.update(pb=pb, teeth_motor=teeth_motor, teeth_a2=teeth_a2)
    ratio = teeth_a2 / teeth_motor
    Dm, De2 = teeth_motor * pb / pi, teeth_a2 * pb / pi
    v['Dm'], v['De2'] = Dm, De2
    Rp = v['Rp2'] = De2 / 2
    Lp = v['Lp'] = length
    bb = Lp - pi / 2 * (Dm + De2)
    C = v['C'] = (bb + sqrt(bb ** 2 - 2 * (De2 - Dm) ** 2)) / 4
    v['Lr'] = sqrt(C ** 2 - ((De2 - Dm) / 2) ** 2)
    th = pi - 2 * asin((De2 - Dm) / (2 * C))
    v['thg'], v['zm'] = degrees(th), teeth_motor * th / (2 * pi)
    v['Fte'], v['Ftn'] = T2 * 1e3 / Rp, v['T2n'] * 1e3 / Rp
    v['Ftekgf'], v['Ftnkgf'] = v['Fte'] / KGF, v['Ftn'] / KGF
    v['Vt'] = abs(w2_rel) * Rp / 1e3
    v['ncn'], v['nce'], v['Ta'] = Ta / v['Ftn'], Ta / v['Fte'], Ta
    v['Frot'] = 9786 / 2
    v['nrot'] = v['Frot'] / v['Fte']
    for nm, t_ in (('H', 600.), ('5M', 712.), ('8M', 1690.), ('14M', 2890.)):
        v['nc' + nm], v['ncn' + nm] = t_ / v['Fte'], t_ / v['Ftn']
    v['Ftes'], v['ncs'] = v['T2s'] * 1e3 / Rp, Ta / (v['T2s'] * 1e3 / Rp)
    v['ncsn'] = 3 * v['ncs']
    v['Fbx'] = T2x * 1e3 / Rp
    v['xrec'] = v['Fte'] / Ta
    v['Tm2'], v['Tm2n'], v['wm2'], v['Pm2'] = T2 / ratio, v['T2n'] / ratio, ratio * abs(w2_rel), T2 * abs(w2_rel)
    v['nm2'] = v['wm2'] * 30 / pi
    v['Tm2r'] = 1.15 * T2 / (ratio * .95)
    v['belt_t0_min'] = v['Fte'] / 2
    v['belt_radial_min'] = 2 * v['belt_t0_min'] * sin(th / 2)
    v['RAcorr'] = rA + v['belt_radial_min'] * (45 + La / 2) / La
    v['FSBc'] = 7650 / v['RAcorr']
    v['LhBc'] = (13400 / v['RAcorr']) ** 3 * 1e6 / (60 * v['n2'])
    v['RAcn'] = bearing_a(1 / fe) + v['belt_radial_min'] * (45 + La / 2) / La
    v['LhBn'] = (13400 / v['RAcn']) ** 3 * 1e6 / (60 * v['n2'])
    v['LhBe'] = v['LhBc']
    # ---------------------------------------------------------------- ETAPA 6
    az = v['az'] = 4.
    v['Faz'] = mp * (G9 + az)
    v['deltaPz'] = mp * az
    v['Jcar'] = 3 * .04375 ** 2 / 2
    v['T4'] = v['Jcar'] * ae
    v['gan'] = (w1 ** 2 * L1 + w2 ** 2 * L2) / 1e3
    v['gat'] = ae * .75
    v['gah'] = hypot(v['gan'], v['gat'])
    eZ = v['eZ'] = 250.
    v['FhZ'] = mp * v['gah']
    v['MsplZ'] = v['FhZ'] * eZ / 1e3
    CAT = {'16': (16, 11, 13.7, 16, 7200., 12600., 67.6, 34.3, .38, .51, .8, 4200), '20': (20, 14, 17.5, 20, 12300., 17800., 118., 55.8, .68, .70, 1.21, 3370),
           '25': (25, 18, 21.9, 25, 19300., 25800., 210., 103., 1.10, .93, 1.79, 2690)}
    for k, c in CAT.items():
        I_ = pi / 64 * (c[2] ** 4 - c[1] ** 4)
        v['Iz' + k], v['nM' + k], v['nC' + k], v['nR' + k], v['nT' + k] = I_, c[6] / v['MsplZ'], c[4] / v['Faz'], c[5] / v['FhZ'], c[7] / v['T4']
        v['nt' + k] = .4 / (c[3] / 1e3) * 60
        v['mB' + k] = c[8] + c[9] + c[10] * .35
        v['Pcr' + k] = pi ** 2 * 206000 * I_ / (2 * 250) ** 2
        v['nP' + k] = v['Pcr' + k] / v['Faz']
        v['fZ' + k] = v['FhZ'] * eZ ** 3 / (3 * 20500 * KGF * I_)
    v['mBNS'] = v['mB25']
    v['difB'] = v['mB25'] - v['mB16']
    EA = v['EA'] = 20500 * KGF
    GA = v['GA'] = EA / (2 * 1.29)
    EL = v['EL'] = 7200 * KGF
    LA1, LA2 = 150., 65.
    dA = v['dA1'] = d_A1
    JA = v['JA1'] = pi * dA ** 4 / 32
    IA = v['IA1'] = JA / 2
    I2s = v['IA2s'] = pi * dA2 ** 4 / 64
    slj = v['sumlJ'] = sum(l / (pi * d ** 4 / 32) for l, d in ((50, dA2), (15, 100), (15, 47.5), (80, dA2)))
    h1, h2 = 40., 33.
    v['h1c'], v['h2c'] = 16.6 / 1e3 / (2770e-9) / 150, 11.5 / 1e3 / (2770e-9) / 125
    Ix1, Iz1 = 150 * h1 ** 3 / 12, h1 * 150 ** 3 / 12
    Ix2, Iz2 = 125 * h2 ** 3 / 12, h2 * 125 ** 3 / 12
    v['Ix1'], v['Iz1'], v['Ix2'], v['Iz2'] = Ix1, Iz1, Ix2, Iz2
    v['t1'] = v['Mzx'] * 1e3 * LA1 / (GA * JA)
    v['t1g'] = degrees(v['t1'])
    v['t2a'] = T2x * 1e3 * slj / GA
    v['dLc'] = v['Fbx'] * v['Lr'] / E_correa
    v['t2c'] = v['dLc'] / Rp
    v['t2'] = v['t2a'] + v['t2c']
    v['t2ag'], v['t2cg'], v['t2g'] = degrees(v['t2a']), degrees(v['t2c']), degrees(v['t2'])
    v['Ecorr'] = E_correa
    v['kb_lin'] = E_correa / v['Lr']
    v['kb_rot'] = v['kb_lin'] * Rp ** 2 / 1000
    v['kb_rot_2'] = 2 * v['kb_rot']

    def vert(Pg, w_1, w_2):
        V_ = Pg + w_2
        M2 = Pg * L2 + w_2 * L2 / 2
        M1 = Pg * 750 + w_2 * (L1 + L2 / 2) + w_1 * L1 / 2
        s = dict(V=V_, M1=M1, M2=M2)
        s['dA1'] = M1 * LA1 ** 2 / (2 * EA * IA)
        s['tA1'] = M1 * LA1 / (EA * IA)
        s['d1'] = V_ * L1 ** 3 / (3 * EL * Ix1) + M2 * L1 ** 2 / (2 * EL * Ix1) + w_1 * L1 ** 3 / (8 * EL * Ix1)
        s['t1'] = V_ * L1 ** 2 / (2 * EL * Ix1) + M2 * L1 / (EL * Ix1) + w_1 * L1 ** 2 / (6 * EL * Ix1)
        s['dA2'] = M2 * LA2 ** 2 / (2 * EA * I2s)
        s['tA2'] = M2 * LA2 / (EA * I2s)
        s['d2'] = Pg * L2 ** 3 / (3 * EL * Ix2) + w_2 * L2 ** 3 / (8 * EL * Ix2)
        s['c'] = s['tA1'] * L1 + s['d1']
        s['g'] = s['tA1'] * 750 + s['d1'] + (s['t1'] + s['tA2']) * L2 + s['d2']
        return s
    S, D = vert(mp * G9, m1 * G9, m2 * G9), vert(mp * az, 0, 0)
    for k, s in (('s', S), ('d', D)):
        for n, xx in s.items():
            v['v' + k + n] = xx
    v['dZc'], v['dZg'] = S['c'] + D['c'], S['g'] + D['g']
    F1, F2, FP = v['F1x'], v['F2x'], v['Fpx']
    Vh = v['Vh'] = F2 + FP
    Mh = v['Mh'] = F2 * L2 / 2 + FP * L2
    v['dhA1'] = v['Fhx'] * LA1 ** 3 / (3 * EA * IA)
    v['dh1'] = Vh * L1 ** 3 / (3 * EL * Iz1) + Mh * L1 ** 2 / (2 * EL * Iz1) + F1 * L1 ** 3 / (8 * EL * Iz1)
    v['th1'] = Vh * L1 ** 2 / (2 * EL * Iz1) + Mh * L1 / (EL * Iz1) + F1 * L1 ** 2 / (6 * EL * Iz1)
    v['dhA2'] = Vh * LA2 ** 3 / (3 * EA * I2s)
    v['dh2'] = FP * L2 ** 3 / (3 * EL * Iz2) + F2 * L2 ** 3 / (8 * EL * Iz2)
    v['cA1'], v['cA2'], v['ccor'] = v['t1'] * 750, v['t2a'] * L2, v['t2c'] * L2
    v['cfl'] = v['dhA1'] + v['dh1'] + v['th1'] * L2 + v['dhA2'] + v['dh2']
    v['dXYc'] = v['t1'] * L1 + v['dhA1'] + v['dh1']
    v['dXYg'] = v['cA1'] + v['cA2'] + v['ccor'] + v['cfl']
    v['dc'], v['dg'] = hypot(v['dZc'], v['dXYc']), hypot(v['dZg'], v['dXYg'])
    for n in ('cA1', 'cA2', 'ccor', 'cfl'):
        v['p' + n] = v[n] / v['dXYg'] * 100
    v['dXYgn'] = v['dXYg'] / 3
    v['sfAl'] = 50.3 * KGF
    N1 = v['N1'] = (m1 * w1 ** 2 * L1 / 2 + m2 * (w1 ** 2 * L1 + w2 ** 2 * L2 / 2) + mp * (w1 ** 2 * L1 + w2 ** 2 * L2)) / 1e3
    N2 = v['N2'] = (m2 * (w1 ** 2 * L1 + w2 ** 2 * L2 / 2) + mp * (w1 ** 2 * L1 + w2 ** 2 * L2)) / 1e3
    v['Mfv1'], v['Mfv2'], v['Mh2'] = (S['M1'] + D['M1']) / 1e3, (S['M2'] + D['M2']) / 1e3, Mh / 1e3
    v['sv1'], v['sh1'], v['sn1'] = v['Mfv1'] * 1e3 * h1 / 2 / Ix1, v['Mzx'] * 1e3 * 75 / Iz1, N1 / (150 * h1)
    v['sv2'], v['sh2'], v['sn2'] = v['Mfv2'] * 1e3 * h2 / 2 / Ix2, Mh * 62.5 / Iz2, N2 / (125 * h2)
    v['se1'], v['se2'] = v['sv1'] + v['sh1'] + v['sn1'], v['sv2'] + v['sh2'] + v['sn2']
    v['ne1'], v['ne2'] = v['sfAl'] / v['se1'], v['sfAl'] / v['se2']
    v['al1'], v['al2'] = N1 * L1 / (EL * 150 * h1) * 1e3, N2 * L2 / (EL * 125 * h2) * 1e3
    k1, k2 = GA * JA / LA1 / 1e3, T2x / v['t2']
    v['k1'], v['k2'] = k1, k2
    I12 = v['I12'] = I_A2 + (m2 * L2 / 2 + mp * L2) * L1 / 1e6
    A, B, C_ = Ix * I_A2 - I12 ** 2, -(k1 * I_A2 + k2 * Ix), k1 * k2
    v['fXY1'] = sqrt((-B - sqrt(B * B - 4 * A * C_)) / (2 * A)) / (2 * pi)
    v['fXY2'] = sqrt((-B + sqrt(B * B - 4 * A * C_)) / (2 * A)) / (2 * pi)
    v['fA1'] = sqrt(k1 / Ix) / (2 * pi)
    mc, mg = m1 / 2 + m2 / 2, m2 / 2 + mp
    v['mcR'], v['mgR'] = mc, mg
    v['fZ'] = sqrt(G9 * 1e3 * (mc * S['c'] + mg * S['g']) / (mc * S['c'] ** 2 + mg * S['g'] ** 2)) / (2 * pi)
    # ---------------------------------------------------------------- ETAPA 7
    v['Vp'] = 3000 / 7.83
    v['hp'] = v['Vp'] / (pi * 8.75 ** 2 / 4) * 10
    v['hg'] = v['hp'] / 3
    v['gFh'], v['gFv'], v['gFv10'] = 3 * v['gah'], 3 * (G9 + az), 3 * (G9 + 10)
    v['gF'], v['gF10'] = hypot(v['gFh'], v['gFv']), hypot(v['gFh'], v['gFv10'])
    v['Nreq'], v['Nreq10'] = 2 * v['gF'] / .3, 2 * v['gF10'] / .3
    be, fc = radians(12), atan(.1)
    br = be + fc
    v['phic'], v['brg'] = degrees(fc), degrees(br)
    F1r = v['F1r'] = 640.
    v['Rc'] = F1r / (2 * sin(br))
    v['Nn'], v['fco'] = v['Rc'] * cos(fc), v['Rc'] * sin(fc)
    v['Nh'], v['Vc'] = v['Rc'] * cos(br), v['Rc'] * sin(br)
    v['amp'] = v['Nh'] / (F1r / 2)
    v['Nid'] = F1r / (2 * tan(be))
    v['etac'] = v['Nh'] / v['Nid'] * 100
    v['F1min'] = .99 * F1r
    v['Nmin0'] = v['F1min'] / (2 * tan(br))
    v['Ngui'] = .10 * v['F1min'] / 2
    v['Nmin'] = v['Nmin0'] - v['Ngui']
    v['Sreal'], v['Sreal10'] = .3 * v['Nmin'] / v['gF'], .3 * v['Nmin'] / v['gF10']
    kr = v['kr'] = 56.6
    v['x1'], v['x2'] = F1r / kr, F1r / kr + 6
    v['F2'], v['F2max'] = F1r + kr * 6, 1.01 * F1r + 1.1 * kr * 6.1
    v['L1r'], v['L2r'], v['pdef'] = 89 - v['x1'], 89 - v['x2'], v['x2'] / 89 * 100
    v['dr'] = 6 * tan(be)
    v['Aan'] = pi / 4 * (50 ** 2 - 16 ** 2)
    v['F6'] = .6 * v['Aan']
    v['Fret0'] = v['F6'] - 999
    v['preq'], v['preqn'] = (v['F2max'] + 60) / (v['Aan'] * .95) * 10, (v['F2'] + 60) / (v['Aan'] * .95) * 10
    v['grip_F1_req'] = v['Nreq'] / (.99 * (1 / (2 * tan(br)) - .05))
    v['grip_F1_req10'] = v['Nreq10'] / (.99 * (1 / (2 * tan(br)) - .05))
    v['grip_F1_max'] = (.7 * v['Aan'] * .95 - 60 - 1.1 * kr * 6.1) / 1.01
    v['grip_p_for_req'] = (1.01 * v['grip_F1_req'] + 1.1 * kr * 6.1 + 60) / (v['Aan'] * .95) * 10
    v['preq_old'] = (v['F2max'] + 60) / (1665 * .95) * 10
    v['mpre'], v['mpre_old'] = 7 - v['preq'], 7 - v['preq_old']
    al = v['Val'] = 152.21 + 21.16 + 31.59 + 7.73 + 4 * 4.23 + 2 * 119.99
    ac = v['Vac'] = 2 * 5.51 + 2 * 4.04 + 23.41 + 6.70 + 7.20 + 1.46 + .44 + 11.96 + 4.69 + 8 * .23 + 4 * .28 + 4 * .31 + 4 * .73 + 4 * .16 + 4 * 5.16 + 4 * .72 + 4 * .04
    v['mal'], v['mac'], v['mcil'], v['macc'], v['mres'] = al * ro_al / 1e3, ac * ro_ac / 1e3, .560 + .072 * 2.5, .019, .40
    v['mgr'] = v['mal'] + v['mac'] + v['mcil'] + v['macc'] + v['mres']
    v['mZG'] = v['mgr'] + v['mBNS']
    v['M_BNS_movil'] = ((v['mgr'] + 3) * .250 + 1.79 * .350 * .125) * v['gah']
    v['nMgr'] = 210. / v['M_BNS_movil']
    v['nM40_alt'] = 687. / (((v['mgr'] + 3) * .250 + 4.51 * .350 * .125) * v['gah'])
    v['excm'], v['pexcm'] = v['mZG'] - 2, v['mZG'] / 2 * 100 - 100
    for name, diameter, moment, torque, transverse in (
        ('A1', dA, hypot(v['Mfv1'], v['Fhx'] * LA1 / 1000), v['Mzx'], v['Fhx']),
        ('A2', 20., v['Mfv2'] + v['belt_radial_min'] * .045, v['T2x'], v['N2']),
    ):
        bending = 32 * moment * 1000 / (pi * diameter ** 3)
        shear = 16 * torque * 1000 / (pi * diameter ** 3)
        direct = 4 * transverse / (3 * pi * diameter ** 2 / 4)
        v.update({f'pin{name}_M': moment, f'pin{name}_T': torque,
                  f'pin{name}_sigma': bending, f'pin{name}_tau': shear,
                  f'pin{name}_vm': sqrt(bending ** 2 + 3 * (shear + direct) ** 2)})
    return v


def todos():
    guia = calcular()
    mr = guia['mZG']
    b = calcular(m_zg=mr)
    V = {'base': b, 'guia': guia, 'real': b, 'real16': calcular(m_zg=b['mgr'] + b['mB16'])}
    casos = dict(d60=dict(d_A1=60), m8=dict(d_A1=60, E_correa=110000 * LBF, Ta=1690., belt=(8., 24, 48, 800.)),
                 m14=dict(d_A1=70, dA2=40, E_correa=121000 * LBF, Ta=2890., belt=(14., 28, 56, 1400.)),
                 dir=dict(d_A1=90, dA2=50, E_correa=1e12), ext=dict(pose=(80, 80)), rel=dict(rel2=True),
                 absoluta=dict(rel2=False), fe2=dict(fe=2.), fe15=dict(fe=1.5), mu25=dict(mu=.25),
                 c88=dict(cl88=(830, 660, 600)), dens=dict(ro_al=2.77, ro_ac=7.68), h217=dict(h_tubo=217.), p72=dict(P7204=(55., 20.)), solo=dict(acopl=False))
    for n, kw in casos.items():
        V[n] = calcular(m_zg=mr, **kw)
    return V


if __name__ == '__main__':
    V = todos()
    json.dump(V, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resultados.json'), 'w'), indent=1)
    if '-q' not in sys.argv:
        K = ('mp', 'Mz', 'Mv', 'Fh', 'Frv', 'Mb', 'VMw', 'nZ45', 'nt', 'nag', 'jPr1', 'jPr2', 'jnfr1', 'jnfr2', 'jnea1', 'jnea2', 'jnfkra1', 'jnfkra2', 'LhA', 'FSA', 'FSB', 'RAcorr', 'FSBc', 'LhBn', 'nHspe', 'nFse', 'nska', 'Tmote', 'T2', 'Tm2r', 'Fte', 'Ftn', 'nce', 'ncn', 'nc8M', 'nc14M', 'nM16', 'nM20', 'nM25', 'fZ25', 'dXYg', 'dZg', 'fXY1', 'fZ', 'Sreal', 'mZG', 'mB25')
        for n in V:
            print(n, {k: float(f'{V[n][k]:.4g}') for k in K})
