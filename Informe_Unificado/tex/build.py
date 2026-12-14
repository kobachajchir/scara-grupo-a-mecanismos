# -*- coding: utf-8 -*-
"""Arma y compila el informe. Uso: python build.py [ruta a tectonic.exe]
1) recalcula motor.py  2) reemplaza <<variable|decimales>>  3) valida referencias y simbolos  4) compila."""
import re, sys, os, subprocess, glob
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'calculo')]
import motor, registro as R, revision, fem_apendice
V = motor.todos()
ERR = []
usado = {'N': set(), 'D': set(), 'F': set()}

ok = lambda k, e: k.split('.')[0] == e
orden = lambda d: sorted(d, key=lambda k: [int(x) for x in k.split('.')])


# ---------- ecuaciones a tamano unico: nunca se escalan; si no entran, se parten
def trozos(t, seps):
    """Parte t en los separadores de nivel superior (fuera de llaves, left/right y entornos)."""
    o, d, i, ini = [], 0, 0, 0
    while i < len(t):
        for s in seps:
            if d == 0 and t.startswith(s, i) and not (s.startswith('\\') and s[-1].isalpha() and t[i + len(s):i + len(s) + 1].isalpha()):
                o.append((t[ini:i], s))
                i += len(s)
                ini = i
                break
        else:
            m = re.match(r'\\(left|right|begin|end)(?![a-z])|\\.|[{}]', t[i:])
            if m:
                g = m[0]
                d += (g in ('{', '\\left', '\\begin')) - (g in ('}', '\\right', '\\end'))
                i += len(g)
            else:
                i += 1
    o.append((t[ini:], ''))
    return o


def versiones(t):
    """A: como viene. B: una igualdad por renglon. C: ademas corta en cada = de nivel superior."""
    m = re.fullmatch(r'\s*\\begin\{aligned\}(.*)\\end\{aligned\}\s*', t, re.S)
    filas = [f for f, _ in trozos(m[1], ['\\\\'])] if m else [t]
    if m:
        A = '\\begin{aligned}' + '\\\\[5pt]'.join(f.strip() for f in filas) + '\\end{aligned}'
    else:
        A = t
    uno = []
    for f in filas:
        c = [x for x, _ in trozos(f, ['&'])]
        pares = [c[k] + (c[k + 1] if k + 1 < len(c) else '') for k in range(0, len(c), 2)] if m else [f]
        for p in pares:
            uno += [x.strip().rstrip(';,').strip() for x, _ in trozos(p, ['\\qquad', '\\quad']) if x.strip(' ;,\n')]
    bf, cf = [], []
    for u in uno:
        e = [x for x, _ in trozos(u, ['='])]
        bf.append(u if len(e) == 1 else e[0] + '&=' + '='.join(e[1:]))
        cf.append(u if len(e) == 1 else e[0] + '&=' + '\\\\[5pt]&='.join(e[1:]))
    w = lambda L: '\\begin{aligned}' + '\\\\[5pt]'.join(L) + '\\end{aligned}'
    return '\n\\autofit{' + A + '}{' + w(bf) + '}{' + w(cf) + '}\n'


def items(t):
    return [x.strip().rstrip(',;').strip() for x, _ in trozos(t, ['\\qquad']) if x.strip()]


LET = 'abcdefghijkl'


def num(x, d):
    s = f'{abs(x):.{d}f}'
    e, _, f = s.partition('.')
    if len(e) > 4:
        e = re.sub(r'(?<=\d)(?=(\d{3})+$)', r'\\,', e)
    return ('-' if x < 0 and float(s) else '') + e + ('{,}' + f if f else '')


def val(m):
    k, _, d = m.group(1).partition('|')
    sc, _, kk = k.rpartition('.')
    d, _, esc = (d or '2').partition('*')
    try:
        x = V[sc or 'base'][kk] * (float(esc) if esc else 1)
    except KeyError:
        ERR.append('variable inexistente: ' + k)
        return '??'
    return num(x, int(d))


def simbolos(k, t):
    """Numeros de nomenclatura de los simbolos presentes en la formula (los de su etapa y los de la Etapa 1)."""
    e, o = k.split('.')[0], []
    if k in getattr(R, 'SIM_SOLO', {}):
        o = list(R.SIM_SOLO[k])
        usado['N'].update(o)
        return r'{\color{nref}Símbolos: ' + ', '.join(r'\hyperlink{N%s}{%s}' % (n, n) for n in o) + '}'
    for n in orden(R.N):
        if n in R.NOAUTO:
            continue
        if n.split('.')[0] in (e, '1') or (e == '3' and n in ('2.11',)) or (e == '7' and n == '6.1'):
            for s in re.split(r',(?![^{]*\})', R.N[n][0]):
                if re.search(r'(?<![A-Za-z\\_,])(?<!_\{)' + re.escape(s.strip()) + r"(?![A-Za-z_'])", t):
                    if (n.split('.')[0] == e or n != '1.23') and not (n == '1.26' and k in ('6.6', '6.7')):
                        o.append(n)
                        usado['N'].add(n)
                    break
    for n in R.SIM_EXTRA.get(k, []):
        if n not in o:
            o.append(n)
            usado['N'].add(n)
    o = orden(o)
    if not o:
        return ''
    return r'{\color{nref}Símbolos: ' + ', '.join(r'\hyperlink{N%s}{%s}' % (n, n) for n in o) + '}'


def fuente(src, fmt=r' \textit{[%s]}'):
    return '; '.join(R.S[x] + fmt % R.ORI[x] for x in src.split('+'))


def formula(m):
    k = m.group(1)
    if k not in R.F:
        ERR.append('formula inexistente ' + k)
        return ''
    usado['F'].add(k)
    t, uso, src = R.F[k]
    it = items(t)
    cuerpo = ''
    for n, x in enumerate(it):
        cuerpo += '\\formlin{%s}{%s}\n' % ('%s)' % LET[n] if len(it) > 1 else '', x)
    return (r'\begin{formula}{F%s}{%s}{%s}{%s}' % (k, uso[0].upper() + uso[1:], fuente(src), simbolos(k, t))) + '\n' + cuerpo + '\\end{formula}'


def proc(t):
    t = re.sub(r'<<([^>]+)>>', val, t)
    t = re.sub(r'^@F([\d.]+)@\s*$', formula, t, flags=re.M)
    for pat, key, reg in ((r'\\nm\{([^}]*)\}', 'N', R.N), (r'\\dt\{([^}]*)\}', 'D', R.D), (r'\\fr\{([^}]*)\}', 'F', R.F)):
        for g in re.findall(pat, t):
            for k in g.split(','):
                k = k.strip()
                if k not in reg:
                    ERR.append(f'{key}{k} no existe')
                usado[key].add(k)
    return t


def refs(m):
    c, g = m.group(1), m.group(2)
    L = {'nm': 'N', 'dt': 'D', 'fr': 'F'}[c]
    pre = '' if L == 'N' else L
    j = ','.join(r'\protect\hyperlink{%s%s}{%s%s}' % (L, k.strip(), pre, k.strip()) for k in g.split(','))
    return ((r'\textsuperscript{\color{%s}\scriptsize[%%s]}' % ('nref' if L == 'N' else 'dref')) if L != 'F' else r'\textcolor{fref}{(%s)}') % j




def tabla_nom(e, anexo=False):
    o = [r'{\begin{longtable}{@{}>{\color{nref}\bfseries}p{0.06\linewidth}>{\raggedright\arraybackslash}p{0.235\linewidth}>{\raggedright\arraybackslash}p{0.455\linewidth}>{\raggedright\arraybackslash}p{0.15\linewidth}@{}}',
         r'\toprule \normalcolor\bfseries N.º & \textbf{Símbolo} & \textbf{Significado} & \textbf{Unidad}\\\midrule\endhead\bottomrule\endfoot']
    for k in orden(R.N):
        if ok(k, e):
            s, t, u = R.N[k]
            o.append(r'%s%s & $%s$ & %s & %s\\' % (r'\hypertarget{N%s}{}' % k if anexo else '', k, s, t.replace('\\\\', '\\'), u.replace('\\\\', '\\')))
    return '\n'.join(o + [r'\end{longtable}}'])


def tabla_dat(e, anexo=False):
    o = [r'{\begin{longtable}{@{}>{\color{dref}\bfseries}p{0.075\linewidth}>{\raggedright\arraybackslash}p{0.335\linewidth}>{\raggedright\arraybackslash}p{0.23\linewidth}>{\raggedright\arraybackslash}p{0.26\linewidth}@{}}',
         r'\toprule \normalcolor\bfseries N.º & \textbf{Dato} & \textbf{Valor} & \textbf{Fuente}\\\midrule\endhead\bottomrule\endfoot']
    for k in orden(R.D):
        if ok(k, e):
            s, v, f = R.D[k]
            o.append(r'%sD%s & %s & %s & %s\\' % (r'\hypertarget{D%s}{}' % k if anexo else '', k, s, v.replace('\\\\', '\\'), R.S[f]))
    return '\n'.join(o + [r'\end{longtable}}'])


def tabla_for(e):
    o = [r'{\begin{longtable}{@{}>{\color{fref}\bfseries}p{0.08\linewidth}>{\raggedright\arraybackslash}p{0.62\linewidth}>{\raggedright\arraybackslash}p{0.22\linewidth}@{}}',
         r'\toprule \normalcolor\bfseries N.º & \textbf{Fórmula y para qué se usa} & \textbf{De dónde sale}\\\midrule\endhead\bottomrule\endfoot']
    for k in orden(R.F):
        if ok(k, e):
            t, u, f = R.F[k]
            it = items(t)
            mx = r'\newline{\color{black!60}Origen mixto: ' + R.MIXTA[k] + '.}' if k in R.MIXTA else ''
            o.append(r'\hypertarget{F%s}{}F%s & \textit{%s}%s & %s%s\\*' % (k, k, u[0].upper() + u[1:], mx, fuente(f, r' \textbf{[%s]}'), ''))
            for n, x in enumerate(it):
                o.append(r'%s & \celda{%s} & \\%s' % ('%s%s' % (k, LET[n]) if len(it) > 1 else '', x, '' if n < len(it) - 1 else r'\addlinespace[7pt]'))
    return '\n'.join(o + [r'\end{longtable}}'])


URL = {'GAT': r'\url{https://fab.cba.mit.edu/classes/865.21/topics/mechanical_design/reference/BeltTensileProperties.pdf}', 'THK': r'\url{https://tech.thk.com/en/products/pdfs/en_a15_306.pdf}',
       'GTT': r'Archivo de proyecto \texttt{Gates\_Timing\_Belt\_Theory.pdf}', 'GTS': r'Archivo de proyecto \texttt{Gates\_Belt\_Sizing\_Guide.pdf}',
       'GTP': r'\href{https://www.gates.com/content/dam/documents-library/sell-sheet/gates-emea-synchro-power-flexbelt-foodindustry-en.pdf}{Ficha técnica de Gates}',
       'GTM': r'\href{https://www.gates.com/content/dam/documents-library/catalogs/industrial-power-transmission-catalogue-en.pdf}{Catálogo de Gates}',
       'GPC': r'\href{https://www.gates.com/content/dam/documents-library/catalogs/poly-chain-gt-carbon-drive-design-manual-en.pdf}{Manual Gates}',
       'SKF': r'\href{https://cdn.skfmediahub.skf.com/api/public/0901d196802809de/pdf_preview_medium/0901d196802809de_pdf_preview_medium.pdf\#page=412}{Catálogo SKF}',
       'SKF6': r'\href{https://cdn.skfmediahub.skf.com/api/public/0901d196802809de/pdf_preview_medium/0901d196802809de_pdf_preview_medium.pdf\#page=410}{Catálogo SKF}',
       'INA': r'\url{https://uk.rs-online.com/web/p/roller-bearings/1947301}; coincide con \url{https://www.applied.com/c-ina-usa-corp--na6903-xl/p/102008818}',
       'GPCt': r'\href{https://www.gates.com/content/dam/documents-library/catalogs/poly-chain-gt-carbon-drive-design-manual-en.pdf}{Manual Gates}',
       'GCK': r'\url{https://groups.io/g/Sitechservo/topic/gates_poly_chain_belts/35070516}', 'BOR': r'\url{https://bordignonsprings.com/en/mold-springs/1l-series/} (catálogo oficial, fila 1L51090)',
       'FES': r'Catálogo guardado en el proyecto, \emph{Parte 7 -- Gripper / Revision}', 'ISO': r'Norma; valores de M10, porque la Tabla 8-11 de Clase 7 da la clase 8.8 sólo para M16--M36', 'DIN': r'Norma DIN 126: espesor 2 mm para M10',
       'NASA': r'Barrett, R.~T., \emph{Fastener Design Manual}, NASA Reference Publication 1228, 1990', 'SHK': r'Placa cargada por un pasador, lectura de la gráfica; contrastada con el FEM de Inventor (Etapa 2)', 'VIB': r'Teoría general de vibraciones de dos grados de libertad', 'FIS': r'Física general', 'DER': r'Equilibrio o cinemática sobre el diagrama de la misma etapa', 'PLN': ''}


def tabla_inv():
    o = [r'{\begin{longtable}{@{}>{\raggedright\arraybackslash}p{0.20\linewidth}>{\raggedright\arraybackslash}p{0.20\linewidth}>{\raggedright\arraybackslash}p{0.52\linewidth}@{}}',
         r'\toprule\textbf{Fórmulas y datos} & \textbf{Origen} & \textbf{De dónde viene}\\\midrule\endhead\bottomrule\endfoot']
    for src in R.S:
        if R.ORI[src] in ('Investigación', 'Conocimiento propio', 'Desarrollo propio', 'Bibliografía') and src not in ('MTR', 'C7f'):
            L = [r'\hyperlink{F%s}{F%s}' % (k, k) for k in orden(R.F) if src in R.F[k][2].split('+')] + [r'\hyperlink{D%s}{D%s}' % (k, k) for k in orden(R.D) if R.D[k][2] == src]
            if L:
                o.append('%s & %s & %s%s\\\\\\addlinespace' % (', '.join(L), R.ORI[src], R.S[src], '. ' + URL[src] if URL.get(src) else ''))
    o.append(r'\end{longtable}}')
    o.append(r'\textbf{Fórmulas de origen mixto} (el principio es de la cátedra y la forma final es propia): ' + '; '.join(r'\hyperlink{F%s}{F%s}: %s' % (k, k, R.MIXTA[k]) for k in orden(R.MIXTA)) + '.')
    return '\n'.join(o)


# --- validaciones del registro
vis = {}
for k, (s, t, u) in R.N.items():
    for x in re.split(r',(?![^{]*\})', s):
        x = x.strip()
        if x in vis:
            ERR.append(f'simbolo repetido {x}: N{vis[x]} y N{k}')
        vis[x] = k
for reg, n in ((R.D, 'D'), (R.F, 'F')):
    for k, t in reg.items():
        if any(x not in R.S for x in t[2].split('+')):
            ERR.append(f'{n}{k}: fuente {t[2]} no definida')
E = ['1', '2', '3', '4', '5', '6', '7']
NOM = dict(zip(E, ['Cinemática, dinámica y cargas', 'Soldadura y sección crítica', 'Juntas atornilladas', 'Rodamientos', 'Planetario y correa', 'Eje Z, eslabones, flechas y modal', 'Gripper']))
out = os.path.join(HERE, 'salida')
os.makedirs(out, exist_ok=True)
_fem = fem_apendice.latex(V['base']).split('%%SPLIT%%')
_res = {'fem_cordon': fem_apendice.resumen_cordon(V['base']) + chr(10) * 2 + _fem[0],
        'fem_agujeros': fem_apendice.resumen_agujeros(V['base']) + chr(10) * 2 + _fem[1], 'fem_precarga': _fem[2]}
for _n, _t in _res.items():
    open(os.path.join(out, _n + '.tex'), 'w', encoding='utf-8').write(_t)
ERR += fem_apendice.controlar(V['base'])
for f in sorted(glob.glob(os.path.join(HERE, '*.tex.in'))):
    t = open(f, encoding='utf8').read()
    t = re.sub(r'^@ANEXO_(NOM|DAT|FOR)@\s*$', lambda m: '\n'.join(r'\needspace{9\baselineskip}\subsection*{Etapa %s: %s}' % (e, NOM[e]) + '\n' + {'NOM': lambda: tabla_nom(e, True), 'DAT': lambda: tabla_dat(e, True), 'FOR': lambda: tabla_for(e)}[m.group(1)]() for e in E), t, flags=re.M)
    t = t.replace('@AUDIT@', revision.tex())
    t = re.sub(r'^@ANEXO_INV@\s*$', lambda m: tabla_inv(), t, flags=re.M)
    t = re.sub(r'^@INICIO(\d)@\s*$', lambda m: r'\subsection{Nomenclatura y datos de la etapa}' + '\nLos números en color son la referencia que se usa en todo el informe: los de nomenclatura (por ejemplo \\textsuperscript{\\color{nref}\\scriptsize[%s.1]}) van al Anexo A, los de datos (D) al Anexo B y los de fórmulas (F) al Anexo C.\n' % m.group(1) + tabla_nom(m.group(1)) + tabla_dat(m.group(1)), t, flags=re.M)
    t = proc(t)
    t = re.sub(r'\\(nm|dt|fr)\{([^}]*)\}', refs, t)
    t = re.sub(r'\\begin\{align\*\}(.*?)\\end\{align\*\}', lambda m: versiones('\\begin{aligned}' + m[1] + '\\end{aligned}'), t, flags=re.S)
    t = re.sub(r'(?m)^(.*?)\\\[([^\n]*?)\\\]\s*$', lambda m: m[1] + versiones(m[2]), t)
    t = re.sub(r'\\t?frac(?![a-z])', r'\\dfrac', t)
    open(os.path.join(out, os.path.basename(f)[:-3]), 'w', encoding='utf8').write(t)
for k in R.F:
    if k not in usado['F']:
        ERR.append(f'F{k} definida y no usada')
print('Avisos:' if ERR else 'Registro validado sin errores.', *ERR, sep='\n  ')
print('N usados %d/%d  D usados %d/%d  F usadas %d/%d' % (len(usado['N']), len(R.N), len(usado['D']), len(R.D), len(usado['F']), len(R.F)))
sys.argv[2:] and print('D sin usar en texto:', [k for k in orden(R.D) if k not in usado['D']])
if len(sys.argv) > 1 and not ERR:
    import shutil
    for doc, dest in (('informe', 'Informe_SCARA_GrupoA.pdf'), ('revision_datos', 'Revision_de_datos_INTERNO.pdf')):
        p = subprocess.run([sys.argv[1], os.path.join(out, doc + '.tex'), '--keep-logs', '-c', 'minimal'], capture_output=True, text=True, encoding='utf8', errors='replace')
        log = open(os.path.join(out, doc + '.log'), encoding='utf8', errors='replace').read()
        print(*[l for l in (p.stdout + p.stderr).split('\n') if l.startswith(('!', 'l.', 'error'))], sep='\n')
        print(doc, 'codigo', p.returncode, 'overfull > 4pt:', [(a, b) for a, b in re.findall(r'Overfull .hbox .([\d.]+)pt too wide. (.*)', log) if float(a) > 4])
        print('   figuras altas:', re.findall(r'Float too large[^\n]*', log), 'overfull v:', len(re.findall(r'Overfull .vbox .(?:[4-9]|\d\d)', log)))
        if p.returncode == 0:
            shutil.copy(os.path.join(out, doc + '.pdf'), os.path.join(HERE, '..', dest))
