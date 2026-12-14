# -*- coding: utf-8 -*-
"""Equilibrio y rigidez analíticos de los eslabones y árboles del SCARA.

Fuerzas en N, longitudes en mm y momentos internos en N·mm. Los diagramas
representan el resultante de las cargas que quedan hacia la punta del corte.
"""
from math import cos, hypot, pi, sin, sqrt


def sumar(a, b):
    return tuple(x + y for x, y in zip(a, b))


def escalar(a, f):
    return tuple(x * f for x in a)


def cruz(a, b):
    x, y, z = a
    p, q, r = b
    return y*r - z*q, z*p - x*r, x*q - y*p


def local(a, angulo):
    x, y, z = a
    return cos(angulo)*x + sin(angulo)*y, -sin(angulo)*x + cos(angulo)*y, z


def seccion(spec, x):
    """Área, centroide e inercias de una sección perpendicular al eslabón."""
    b, h = spec['width'], spec['height']
    regiones = [(b, h, h/2)]
    x0, x1, ancho, prof = spec['alivio_mm']
    if x0 <= x <= x1:
        regiones.append((-ancho, prof, h - prof/2))
    for eje, paso, asiento, profundidad in spec['seats']:
        dist = abs(x - eje)
        cuerda = lambda d: 2 * sqrt(max(0., (d/2)**2 - dist**2))
        regiones.append((-cuerda(paso), h, h/2))
        regiones.append((-(cuerda(asiento) - cuerda(paso)), profundidad, h - profundidad/2))
    area = sum(w * altura for w, altura, _ in regiones)
    zc = sum(w * altura * z for w, altura, z in regiones) / area
    iy = sum(w * altura * (altura**2/12 + (z-zc)**2) for w, altura, z in regiones)
    iz = sum(w**3 * altura/12 for w, altura, _ in regiones)
    # Constante rectangular aproximada. El espesor del piso representa
    # el tramo aliviado; en torno a los taladros se requiere un cálculo local.
    altura = h - prof if x0 <= x <= x1 else h
    j = b * altura**3 * (1/3 - .21 * altura/b * (1 - (altura/b)**4/12))
    return area, iy, iz, zc, j


def diagramas(v, piezas, kgf):
    l1, l2 = (s['length'] for s in piezas)
    e_z = v['eZ']
    desnivel = v['LA2_brazo']
    m1, m2, mp = v['m1'], v['m2'], v['mp']
    e_al = v['EL']
    g_al = e_al / (2 * (1 + .33))

    def tramos(ang1, ang2, az, frenado=True):
        u, u2 = (cos(ang1), sin(ang1), 0.), (cos(ang2), sin(ang2), 0.)
        inicial2 = (l1*u[0], l1*u[1], desnivel)
        def inercia(dir_, vel, s):
            if not frenado:
                return (0., 0., 0.)
            return escalar(sumar(escalar(dir_, vel**2), cruz((0., 0., v['ae']), dir_)), s/1000)
        a2 = inercia(u, v['w1'], l1)
        a_end = sumar(a2, inercia(u2, v['w2'], l2))
        f_p = (mp*a_end[0], mp*a_end[1], -mp*(9.81 + az))

        def corte(u_, l, s, masa, a0, a1, fext, rext, mext):
            rem = l-s
            at = sumar(a0, escalar(sumar(a1, escalar(a0, -1)), s/l))
            q0 = (masa*at[0]/l, masa*at[1]/l, -masa*9.81/l)
            grad = (masa*(a1[0]-a0[0])/l**2, masa*(a1[1]-a0[1])/l**2, 0.)
            fq = sumar(escalar(q0, rem), escalar(grad, rem**2/2))
            mq = cruz(u_, sumar(escalar(q0, rem**2/2), escalar(grad, rem**3/3)))
            return sumar(fq, fext), sumar(sumar(mq, cruz(rext, fext)), mext)

        def a2_corte(s):
            return corte(u2, l2, s, m2, a2, a_end, f_p,
                         sumar(escalar(u2, l2-s), (0., 0., -e_z)), (0., 0., 0.))
        f2, m2_ext = a2_corte(0.)

        def a1_corte(s):
            return corte(u, l1, s, m1, (0., 0., 0.), a2, f2,
                         sumar(inicial2, escalar(u, -s)), m2_ext)
        return a1_corte, a2_corte

    extendido = tramos(0., 0., v['az'])
    vertical = tramos(0., 0., v['az'], frenado=False)
    asignado = tramos(v['phi1r'], v['phi2r'], 0.)
    f_a1, m_a1 = asignado[0](0.)
    _, m_a2 = asignado[1](0.)
    d_h, d_v = 0., 0.
    resultados = {}
    for i, (spec, caso, carga_v) in enumerate(zip(piezas, extendido, vertical), 1):
        l = spec['length']
        rows = []
        dx = dy = dz = tx = ty = tz = sigma_max = 0.
        for j in range(l):
            s = j + .5
            (n, vy, vz), (t, my, mz) = caso(s)
            _, (_, my_gravedad, _) = carga_v(s)
            area, iy, iz, zc, jt = seccion(spec, s)
            dx += n/(e_al*area)
            dy += mz*(l-s)/(e_al*iz)
            dz -= my_gravedad*(l-s)/(e_al*iy)
            tx += t/(g_al*jt)
            ty += my_gravedad/(e_al*iy)
            tz += mz/(e_al*iz)
            sig = abs(n)/area + max(abs(my), abs(my_gravedad))*max(zc, spec['height']-zc)/iy + abs(mz)*spec['width']/2/iz
            z_menor = spec['height'] - spec['alivio_mm'][3] if spec['alivio_mm'][0] <= s <= spec['alivio_mm'][1] else spec['height']
            tau = abs(t)*z_menor/jt + 1.5*hypot(vy, vz)/area
            vm = hypot(sig, sqrt(3)*tau)
            if vm > sigma_max:
                sigma_max, seccion_max = vm, s
        for s in sorted({0, l, *range(0, l, 5), *[round(x, 1) for x in spec['alivio_mm'][:2]]}):
            (n, vy, vz), (t, my, mz) = caso(s)
            rows.append([s, n, vy, vz, my/1000, mz/1000, t/1000])
        prefix = f'esl{i}_'
        v.update({prefix + k: val for k, val in dict(vm=sigma_max, n=50.3*kgf/sigma_max, xcrit=seccion_max,
                                                     dx=dx, dy=dy, dz=dz, dz_abs=abs(dz), tx=tx, ty=ty, tz=tz).items()})
        r = (l2, 0., desnivel-e_z) if i == 1 else (0., 0., -e_z)
        drift = sumar((dx, dy, dz), cruz((tx, ty, tz), r))
        d_h += drift[1]
        d_v += drift[2]
        resultados[f'esl{i}'] = rows
    v['esl_flecha_xy'] = abs(d_h)
    v['esl_flecha_z'] = abs(d_v)
    v['esl_flecha_xy_cota'] = abs(d_h) + v['cA1'] + v['cA2'] + v['ccor'] + abs(v['dhA1']) + abs(v['dhA2'])
    v['esl_flecha_z_cota'] = abs(d_v) + abs(v['vstA1'] + v['vdtA1'])*(l1 + l2) + abs(v['vstA2'] + v['vdtA2'])*l2
    # Flechas totales con los eslabones R03 (sección variable y giros) en lugar de la viga simple.
    v['esl_viga_z'] = v['dZg'] - (v['esl_flecha_z_cota'] - v['esl_flecha_z'])
    v['esl_viga_xy'] = v['dh1'] + v['th1']*l2 + v['dh2']
    v['esl1_viga_z'] = v['vsd1'] + v['vdd1']
    v['dZc_R03'] = v['dZc'] - (v['vsd1'] + v['vdd1']) + v['esl1_dz_abs']
    v['dXYc_R03'] = v['dXYc'] - v['dh1'] + abs(v['esl1_dy'])
    v['cfl_R03'] = v['dhA1'] + v['dhA2'] + v['esl_flecha_xy']
    v['dc_R03'] = (v['dZc_R03']**2 + v['dXYc_R03']**2) ** .5
    v['dg_R03'] = (v['esl_flecha_z_cota']**2 + v['esl_flecha_xy_cota']**2) ** .5
    for n in ('cA1', 'cA2', 'ccor'):
        v['p' + n + '_R03'] = v[n] / v['esl_flecha_xy_cota'] * 100
    v['pcfl_R03'] = v['cfl_R03'] / v['esl_flecha_xy_cota'] * 100
    v['esl_Fx_raiz'] = f_a1[0]
    v['esl_Fy_raiz'] = f_a1[1]
    v['esl_Mz_raiz'] = m_a1[2]/1000
    v['esl_Mz_A2'] = m_a2[2]/1000
    return resultados


def vm_circular(diametro, momento, torque, fuerza, kt=1., kts=1.):
    flexion = kt * 32 * momento / (pi * diametro**3)
    corte = kts * 16 * torque / (pi * diametro**3) + 16 * fuerza / (3 * pi * diametro**2)
    return hypot(flexion, sqrt(3) * corte)


def diametro_minimo(tension_admisible, momento, torque, fuerza, kt=1., kts=1.):
    inferior, superior = 1., 150.
    for _ in range(28):
        medio = (inferior + superior) / 2
        if vm_circular(medio, momento, torque, fuerza, kt, kts) > tension_admisible:
            inferior = medio
        else:
            superior = medio
    return superior


def arboles(v, kgf):
    """Cribado estático de secciones nominales con flexión, torsión y corte."""
    fluencia = v['shaft_yield'] = 65 * kgf
    objetivo = v['shaft_target'] = 2.0
    # Sección junto al apoyo superior. M = momento de peso más el
    # transporte de la fuerza lateral hasta ese plano.
    f_a1 = v['Frv']
    m_a1 = hypot(v['Mvy']*1000 + v['Lv']*v['Frx'], -v['Mvx']*1000 + v['Lv']*v['Fry'])
    # En A2 se toman juntos, como envolvente, peso, inercia suspendida
    # y correa en voladizo desde el apoyo superior (45 - 20/2 mm).
    f_a2 = max(v['RAcorr'], v['RBcorr'])
    m_a2 = v['MfA2']*1000 + v['MA2_zg']*1000 + v['belt_radial_e']*(45 - 20/2)
    for i, (m, t, f, dims) in enumerate((
        (m_a1, v['Mz']*1000, f_a1, (30, 35, 40)),
        (m_a2, v['T2']*1000, f_a2, (20, 25, 35))
    ), 1):
        p = f'arb{i}_'
        v[p+'M'], v[p+'T'], v[p+'V'] = m/1000., t/1000., f
        for d in dims:
            n = fluencia / vm_circular(d, m, t, f)
            n_ch = fluencia / vm_circular(d, m, t, f, 2.14, 3.)
            v[p+f'n{d}'], v[p+f'n_ch{d}'] = n, n_ch
        for tag, kt, kts in (('liso', 1., 1.), ('chaveta', 2.14, 3.)):
            v[p+'dmin_'+tag] = diametro_minimo(fluencia / objetivo, m, t, f, kt, kts)
    # Componentes en A2 con Ø25, para comparar con el generador de ejes de Inventor.
    d = 25.
    v['arb2_sig25'] = 32 * m_a2 / (pi * d**3)
    v['arb2_tau25'] = 16 * v['T2']*1000 / (pi * d**3)
    v['arb2_tauV25'] = 16 * f_a2 / (3 * pi * d**2)
    v['arb2_vm25'] = vm_circular(d, m_a2, v['T2']*1000, f_a2)
    v['arb2_inv_n'] = fluencia / 151.938
