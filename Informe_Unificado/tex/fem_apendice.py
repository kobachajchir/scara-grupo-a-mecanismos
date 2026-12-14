"""Textos de los FEM nativos de Inventor (cordon y agujeros D1). Todo numero sale de inventor/FEM_Inventor/*.json o del motor."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FEM = ROOT / 'inventor/FEM_Inventor'
IMG = '../../inventor/FEM_Inventor/Capturas/'


def _j(n):
    return json.loads((FEM / n).read_text(encoding='utf-8'))


def d(x, n=2):
    return f'{x:.{n}f}'.replace('.', '{,}').replace('-', '-')


def p(x, n=1):
    t = f'{x:+.{n}f}'
    t = t[1:] if float(t) == 0 else t
    return '$' + t.replace('.', '{,}') + r'\,\%$'


def ent(x):
    return f'{int(round(x)):,}'.replace(',', r'\,')


def datos():
    r = {k: _j(f) for k, f in dict(i2='R1_h2_integracion.json', i1='R1_h1_integracion.json', i08='R1_h08_integracion.json', n1='R1_h1.json', n08='R1_h08.json',
                                   a2='R2_h2.json', a1='R2_h1.json', pre='R3_precarga.json', p5='R3_precarga_500.json', nat='reacciones_nativas.json').items()}
    return r


def controlar(b):
    """El FEM tiene que corresponder a las mismas cargas que el motor; si no, hay que volver a correrlo."""
    r, e = datos(), []
    if abs(r['i08']['informe_VMw'] / b['VMw'] - 1) > 1e-6:
        e.append('FEM del cordon desactualizado: cambio sigma_w en el motor. Volver a correr Inventor y garganta.py')
    for i in range(1, 7):
        if abs(r['a1'][f'agujero_{i}']['V'] / b[f'D1_{i}_v'] - 1) > 1e-6:
            e.append('FEM de agujeros desactualizado: cambio el corte del perno %d' % i)
    if abs(r['pre'].get('Pa', 500) - b['jPa1']) > 1e-9 or any(abs(r['pre'][f'perno_{i}']['W_informe'] / b[f'D1_{i}_w'] - 1) > 1e-6 for i in range(1, 7)):
        e.append('FEM de precarga desactualizado: cambio P_a o W. Volver a correr Inventor y precarga.py')
    return e


def fig(nombre, ancho, texto):
    return r'\begin{figure}[!htb]\centering\includegraphics[width=%s\linewidth]{%s%s}\caption{%s}\end{figure}' % (ancho, IMG, nombre, texto)


def par(n1, n2, texto, w='.49'):
    return (r'\begin{figure}[!htb]\centering\includegraphics[width=%s\linewidth]{%s%s}\hfill\includegraphics[width=%s\linewidth]{%s%s}\caption{%s}\end{figure}'
            % (w, IMG, n1, w, IMG, n2, texto))


def tabla(cols, cab, filas, titulo):
    return (r'\begin{table}[H]\centering\setlength{\tabcolsep}{4pt}\caption{' + titulo + r'}\begin{tabular}{' + cols + r'}\toprule ' + cab + r'\\\midrule ' +
            r'\\'.join(filas) + r'\\\bottomrule\end{tabular}\end{table}')


def resumen_cordon(b):
    r = datos()
    q, n = r['i08'], r['n08']
    lo, hi, inf = q['fem_equivalente'], n['fem_equivalente'], b['VMw']
    return (r'\paragraph{Contraste con elementos finitos (Inventor).} En la garganta, la tensión media $\sqrt{\sigma^2+3\tau^2}$ máxima da entre ' + d(lo) + ' y ' + d(hi) +
            r'$\MPa$ según el método de promediado, frente a $' + d(inf) + r'\MPa$ del cálculo: la diferencia es de ' + p(100 * (lo / inf - 1)) + ' a ' + p(100 * (hi / inf - 1)) +
            r'. En el tubo, a media altura, $' + d(n['tubo_fem']) + '$ contra $' + d(n['tubo_ana']) + r'\MPa$ (' + p(n['tubo_dif_pct']) + r'). El detalle del modelo sigue a continuación.')


def resumen_agujeros(b):
    a = datos()['a1']['agujero_2']
    return (r'\paragraph{Contraste con elementos finitos (Inventor).} El FEM aplica presión cosenoidal, es decir, sin holgura: se compara con $K_t\,\sigma_{nom}=' + d(b['smax0']) +
            r'\MPa$. La tensión circunferencial en el borde da $' + d(a['aro_95']) + r'\MPa$ (percentil 99) y $' + d(a['aro_max']) + r'\MPa$ (máximo nodal): ' +
            p(100 * (a['aro_95'] / b['smax0'] - 1)) + ' y ' + p(100 * (a['aro_max'] / b['smax0'] - 1)) + r'. El detalle del modelo sigue a continuación.')


def latex(b):
    r = datos()
    q, n, a1, a2, pre, nat = r['i08'], r['n08'], r['a1'], r['a2'], r['pre'], r['nat']
    o = [r'Análisis de tensión de Autodesk Inventor Professional 2027.2: estático, lineal, tetraedros de 10 nodos. Material con $E=191\,230\MPa$ y $\nu=0{,}29$ (Clase 7). Los apoyos son ideales y no hay contacto ni fatiga en el modelo. Capturas en escala de deformación real.']
    # ------------------------------------------------ cordon
    o.append(r'\paragraph{Verificación por elementos finitos (Inventor): modelo y resultados.}')
    o.append(r'\textbf{Modelo.} Brida D1, tubo $\varnothing203/183$, filetes de 6 mm y brida D2 en un solo cuerpo. Una holgura de 0,2 mm bajo el tubo obliga a que toda la carga pase por el filete, igual que la hipótesis de Clase 6. '
             r'\textbf{Cargas} reducidas a la cara superior ($z=270\mm$; $\vec F_R$ viene del eje del brazo, 59 mm más arriba): $\vec F=(%s;\,%s;\,%s)\,\mathrm N$ y $\vec M=(%s;\,%s;\,%s)\,\mathrm{N\,m}$. \textbf{Apoyo:} cara inferior de la brida fija ($z=15\mm$). '
             r'\textbf{Malla:} tamaño medio 15 mm, factor de crecimiento 1,5 y control local en el filete y en la cara de la raíz.'
             % (d(b['Frx']), d(b['Fry']), d(-b['Fz']), d(b['MD2x']), d(b['MD2y']), d(b['Mz'])))
    c = nat['cordon']
    man = (-b['Frx'], -b['Fry'], b['Fz'], -b['MD1x'], -b['MD1y'], -b['Mz'])
    o.append(tabla('lrrrrrr', r'&$R_x$ [N]&$R_y$ [N]&$R_z$ [N]&$M_x$ [N·m]&$M_y$ [N·m]&$M_z$ [N·m]',
                   ['Inventor&' + '&'.join('$%s$' % d(x, 1) for x in c), 'Equilibrio a mano&' + '&'.join('$%s$' % d(x, 1) for x in man)],
                   r'Reacciones en el apoyo del modelo (cara inferior de la brida D1, $z=15\mm$). El vuelco del peso y el de $\vec F_R$ se componen: no se restan. Leídas con la malla de 0,8 mm.'))
    fil = [f"{h}&${ent(x['nodos'])}$&${ent(x['elementos'])}$&${d(x['fem_equivalente'])}$&${d(x['vm_pico_global'], 1)}$" for h, x in (('2 mm', r['i2']), ('1 mm', r['i1']), ('0,8 mm, raíz refinada', q))]
    o.append(tabla('lrrrr', r'Malla local&Nodos&Elementos&Media en garganta [MPa]&Pico [MPa]', fil,
                   r'Convergencia. La media se estabiliza; el pico de la raíz crece sin límite porque es un vértice entrante (singularidad) y no se usa.'))
    o.append(par('F1_cordon_general_malla_r.jpg', 'F1_cordon_detalle_malla_r.jpg', r'Cordón: Von Mises con la malla de 0,8 mm. Escala limitada a 3 MPa para que se vea la distribución.'))
    o.append(fig('G1_corte_garganta.png', '.50', r'Corte del cordón reconstruido con los resultados nodales de Inventor. La garganta va de la raíz al medio de la cara.'))
    o.append(r'\textbf{Promedio en la garganta.} Inventor no linealiza tensiones, así que se leyeron los resultados nodales y se usaron dos métodos: a)~integrar las tensiones sobre la garganta; b)~sumar las fuerzas nodales que la cruzan. '
             r'El primero recupera $%s\,\%%$ menos de momento que el aplicado y el segundo $%s\,\%%$ más: acotan el valor por debajo y por encima.'
             % (d(100 * (1 - _m(q['M_garganta']) / _m(q['M_cargas'])), 1), d(100 * (_m(n['M_garganta']) / _m(n['M_cargas']) - 1), 1)))
    fil = []
    for t, v in (('Cálculo, línea media', n['ana_equivalente_linea_media']), ('Cálculo, fibra externa', n['ana_equivalente_fibra_externa']), (r"$\sigma'_w$ de la Etapa 2", b['VMw'])):
        fil.append(f"{t}&${d(v)}$&{p(100 * (q['fem_equivalente'] / v - 1))}&{p(100 * (n['fem_equivalente'] / v - 1))}")
    o.append(tabla('lrrr', r'&[MPa]&a) integración ($%s$)&b) f. nodales ($%s$)' % (d(q['fem_equivalente']), d(n['fem_equivalente'])), fil, r'Desviación del valor máximo. La meta de la cátedra es $\le10\,\%$.'))
    o.append(fig('G2_garganta_por_angulo.png', '.66', r'Tensión en la garganta alrededor del cordón. Los máximos coinciden; punto a punto la diferencia cuadrática media es de ' + d(q['dif_rms_equivalente_pct'], 1) +
                 r'\,\%, porque el cálculo reparte el corte parejo y el filete también lo toma en dirección radial (' + d(n['fem_radial']) + ' contra ' + d(n['ana_radial']) + ' MPa).'))
    # ------------------------------------------------ agujeros corte
    o.append('%%SPLIT%%')
    o.append(r'\paragraph{Verificación por elementos finitos (Inventor): corte en los agujeros.}')
    o.append(r'\textbf{Modelo.} Brida $\varnothing300\times25\mm$ de SAE 1045 con seis pasos $\varnothing11$ en $R_{bc}=130\mm$. Arandelas de $\varnothing21\times2\mm$ y pie del cordón modelados como resaltos. '
             r'\textbf{Carga:} de rodamiento en la pared de cada agujero, opuesta al $\vec V_i$ de la Etapa 3. \textbf{Apoyo:} pie del cordón fijo y base sin fricción. Representa la junta ya deslizada, el caso desfavorable para el agujero. '
             r'Reacción nativa: $(%s;\,%s)\,\mathrm N$ y $%s\,\mathrm{N\,m}$, iguales a las cargas (malla de 2 mm).' % tuple(d(x, 1) for x in nat['corte']))
    fil = []
    for i in range(1, 7):
        u, w = a1[f'agujero_{i}'], a2[f'agujero_{i}']
        k = b['Kth'] * u['V'] / b['Anet']
        fil.append(f"{i}&${d(u['V'], 1)}$&${d(k)}$&${d(w['aro_95'])}$&${d(u['aro_95'])}$&${d(u['aro_max'])}$&${d(u['vm_max'])}$&{p(100 * (u['aro_95'] / k - 1))}")
    o.append(tabla('rrrrrrrr', r'Ag.&$V_i$ [N]&$K_t\sigma_{nom}$&$p_{99}$ (2)&$p_{99}$ (1)&máx. (1)&V. Mises&Desv.', fil,
                   r'Tensión circunferencial en el borde, MPa. Entre paréntesis, la malla en mm (%s y %s nodos). Desv.: $p_{99}$ (1) contra el cálculo. En la de 2 mm el agujero 5 quedó sin control local.' % (ent(a2['nodos']), ent(a1['nodos']))))
    des = {i: 100 * (a1[f'agujero_{i}']['aro_95'] / (b['Kth'] * a1[f'agujero_{i}']['V'] / b['Anet']) - 1) for i in range(1, 7)}
    fuera = [i for i in des if abs(des[i]) > 10]
    o.append('Los agujeros 1 y 2, los más cargados, difieren ' + p(des[1]) + ' y ' + p(des[2]) + '. ' + (r'Los seis quedan dentro del $10\,\%$.' if not fuera else
             r'Sólo supera el $10\,\%$ el agujero ' + ', '.join(map(str, fuera)) + ' (' + ', '.join(p(des[i]) for i in fuera) + '): está menos cargado y ahí el cálculo queda por encima, del lado seguro.') +
             ' El máximo nodal es algo mayor que el percentil 99 por dispersión local de la malla.')
    o.append(par('F2_agujeros_general_h1_r.jpg', 'F2_agujero2_malla_h1_r.jpg', r'Agujeros D1, corte: Von Mises general y detalle del agujero 2 con la malla de 1 mm.'))
    # ------------------------------------------------ precarga
    o.append('%%SPLIT%%')
    o.append(r'\subsection{Verificación por elementos finitos de la precarga en D1}')
    o.append(r'Mismo modelo de Inventor que el de los agujeros (Etapa 2): estático, lineal, tetraedros de 10 nodos, $E=191\,230\MPa$ y $\nu=0{,}29$.')
    o.append(r'\textbf{Carga.} $P_a+W_i\,r/(1+r)$ en cada arandela y la resultante de la columna en el pie del cordón. \textbf{Apoyo:} base adherida a la placa. %s nodos. ' % ent(pre['nodos']) +
             r'Reacción nativa de la precarga adoptada en fuerza: $(%s;\,%s;\,%s)\,\mathrm N$. En momento: $(%s;\,%s;\,%s)\,\mathrm{N\,m}$. Coincide con el equilibrio a la precisión de lectura.' %
             tuple(d(x, 1) for x in nat['precarga']))
    R = [r['p5'], _j('R3_precarga_700.json'), pre, _j('R3_precarga_1300.json')]
    headers = '&'.join(ent(x) for x in (500, R[1]['Pa'], pre['Pa'], R[3]['Pa']))
    fil = [f"{i}&" + '&'.join(f"${ent(x[f'perno_{i}']['N'])}$" for x in R) + '&' + '&'.join(f"${d(x[f'perno_{i}']['V'], 0)}$" for x in R) for i in range(1, 7)]
    fil.append(r'\midrule Área que tiende a abrir&' + '&'.join('$' + d(x['area_traccionada_pct'], 1) + r'\,\%$' for x in R) + '&&&&')
    o.append(tabla('lrrrrrrrr', r'&\multicolumn{4}{c}{Normal [N] con $P_a$ [kgf]}&\multicolumn{4}{c}{Corte [N] con $P_a$ [kgf]}\\\cmidrule(lr){2-5}\cmidrule(lr){6-9}Perno&' + headers + '&' + headers, fil,
                   r'Fuerzas en la base dentro de un radio de 24 mm por perno. Inventor resuelve los casos de 500 y 1000 kgf. Las cotas de 700 y 1300 kgf se obtienen por superposición.'))
    o.append(par('F3_precarga_1000_malla_r.jpg', 'G3_contacto_D1.png', r'Corrida nativa con ' + ent(b['jPa1']) + r' kgf. Izquierda, Von Mises con malla y escala Real. Derecha, presión en la base. La línea blanca marca presión nula.', '.40'))
    o.append(r'\textbf{Lectura.} Alrededor de los pernos la junta queda comprimida y la normal crece con $P_a$. El área que tiende a abrirse baja de %s a %s\,\%% al duplicar la precarga. El percentil 99,9 de la tracción normal pasa de $%s$ a $%s\MPa$. La propia precarga redistribuye tensiones entre pernos en el modelo adherido. '
             r'El corte también crece con $P_a$ porque incluye una componente radial autoequilibrada del aplastamiento, que no es carga a transmitir: por eso la seguridad al deslizamiento es la de la Etapa 3 y no la de esta tabla. El modelo es lineal y adherido; muestra una tendencia y no reemplaza un estudio de contacto.'
             % (d(r['p5']['area_traccionada_pct'], 1), d(pre['area_traccionada_pct'], 1), d(r['p5']['sz_max']), d(pre['sz_max'])))
    return '\n\n'.join(o)


def _m(v):
    return sum(x * x for x in v) ** .5
