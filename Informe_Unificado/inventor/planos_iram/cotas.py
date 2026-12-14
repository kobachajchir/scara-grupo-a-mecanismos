"""Acotado automático IRAM 4513 sobre vistas nativas de Inventor.

- Diámetros: una cota por diámetro distinto; si se repite, con prefijo "N x".
- Radios: una cota por radio distinto de arco (sin redondeos menores a 1 mm).
- Posiciones: cotas por coordenadas (ordenadas) desde una arista de referencia, horizontales
  y/o verticales según la vista, para aristas rectas y centros de agujeros.
Coordenadas de hoja en cm (API) y tolerancias en mm de modelo.
"""
import math

LINEAS = (5250, 5251)
CIRCULO, ARCO = 5252, 5253


def configurar_estilo(drawing, alto_texto=3.0):
    st = drawing.StylesManager.ActiveStandardStyle
    for ds in (st.ActiveObjectDefaults.LinearDimensionStyle,):
        try:
            ds.LinearPrecision = 41730          # un decimal
            ds.TrailingZeroDisplay = False      # 11 y no 11,0
            ds.DecimalMarkerType = 69633 if False else ds.DecimalMarkerType
            ds.TextStyle.FontSize = alto_texto / 10
            ds.TextStyle.Font = "Arial"
        except Exception:
            pass


def segmentos(vista, ocultas=True):
    """(curva, segmento, tipo) visibles de la vista."""
    out = []
    dc = vista.DrawingCurves
    for i in range(1, dc.Count + 1):
        c = dc.Item(i)
        for j in range(1, c.Segments.Count + 1):
            s = c.Segments.Item(j)
            if not s.Visible:
                continue
            if s.HiddenLine and not ocultas:
                continue
            out.append((c, s, s.GeometryType, bool(s.HiddenLine)))
    return out


def _agrupar(valores, tol):
    """Agrupa valores (clave numérica, payload) con tolerancia; devuelve [(valor, [payload...])]."""
    grupos = []
    for v, p in sorted(valores, key=lambda t: t[0]):
        if grupos and abs(v - grupos[-1][0]) <= tol:
            grupos[-1][1].append(p)
        else:
            grupos.append([v, [p]])
    return grupos


def acotar_vista(app, sheet, vista, horizontal=True, vertical=True, diametros=True, radios=True,
                 max_ordenadas=16, solo_circulos=False, dentro_lim=None, excluir_x=(), excluir_y=(),
                 lado_h="arriba", lado_v="izq"):
    tg = app.TransientGeometry
    gd = sheet.DrawingDimensions.GeneralDimensions
    od = sheet.DrawingDimensions.OrdinateDimensionSets
    esc = vista.Scale
    tol = 0.05 * esc / 10                      # 0,05 mm de modelo, en cm de hoja
    segs = segmentos(vista)
    hechos = {"diam": 0, "radio": 0, "ord_h": 0, "ord_v": 0, "err": []}
    cx, cy, hw, hh = vista.Position.X, vista.Position.Y, vista.Width / 2, vista.Height / 2

    circulos = [(c, s) for c, s, t, h in segs if t == CIRCULO or (t == ARCO and abs(s.Geometry.SweepAngle) >= math.pi - 0.01)]
    arcos = [(c, s) for c, s, t, h in segs if t == ARCO and not h and abs(s.Geometry.SweepAngle) < math.pi - 0.01]
    lineas = [(c, s) for c, s, t, h in segs if t in LINEAS]
    lineas_vis = [(c, s) for c, s, t, h in segs if t in LINEAS and not h]
    circ_vis = [(c, s) for c, s in circulos if not s.HiddenLine]
    if len(lineas) > 400:                     # dentado u otra geometría densa: sólo círculos
        solo_circulos = True

    # ---------------------------------------------------------------- diámetros
    if diametros and circulos:
        grupos = _agrupar([(s.Geometry.Radius, (c, s)) for c, s in circulos], tol)
        angulos = [40, 140, 220, 320, 65, 115, 245, 295, 20, 160]
        for k, (r, miembros) in enumerate(sorted(grupos, key=lambda g: -g[0])):
            # Círculos ocultos sólo si no hay uno visible del mismo diámetro.
            vis = [m for m in miembros if not m[1].HiddenLine] or miembros
            # Contar posiciones distintas (concéntricos repetidos por aristas duplicadas no suman).
            centros = _agrupar([(m[1].Geometry.Center.X * 1000 + m[1].Geometry.Center.Y, m) for m in vis], tol * 1000)
            n = len(centros)
            if n > 12:
                continue
            c, s = vis[0]
            # Elegir el círculo más alejado del centro de la vista para repetidos (queda más legible).
            if n > 1:
                def _peso(m):
                    gx, gy = m[1].Geometry.Center.X - cx, m[1].Geometry.Center.Y - cy
                    return math.hypot(gx, gy) * (1 + math.cos(math.atan2(gy, gx) + math.pi / 4))
                c, s = max(vis, key=_peso)
            g = s.Geometry
            ang = math.radians(angulos[k % len(angulos)])
            if n > 1:
                ang = math.atan2(g.Center.Y - cy, g.Center.X - cx) or ang
            dist = g.Radius + 0.6 + 0.25 * (k % 3)
            p = tg.CreatePoint2d(g.Center.X + dist * math.cos(ang), g.Center.Y + dist * math.sin(ang))
            try:
                dim = gd.AddDiameter(p, sheet.CreateGeometryIntent(c))
                if n > 1:
                    ft = dim.Text.FormattedText
                    dim.Text.FormattedText = f"{n} x " + ft
                hechos["diam"] += 1
            except Exception as e:
                hechos["err"].append(f"diam {e}")

    # ---------------------------------------------------------------- radios
    if radios and arcos and not solo_circulos:
        grupos = _agrupar([(s.Geometry.Radius, (c, s)) for c, s in arcos if s.Geometry.Radius / esc * 10 >= 1.0], tol)
        grupos = [g for g in grupos if len(g[1]) <= 6]
        for k, (r, miembros) in enumerate(grupos[:6]):
            c, s = miembros[0]
            g = s.Geometry
            a = (g.StartAngle + g.SweepAngle / 2)
            p = tg.CreatePoint2d(g.Center.X + (g.Radius + 0.6) * math.cos(a), g.Center.Y + (g.Radius + 0.6) * math.sin(a))
            try:
                dim = gd.AddRadius(p, sheet.CreateGeometryIntent(c))
                if len(miembros) > 1:
                    dim.Text.FormattedText = f"{len(miembros)} x " + dim.Text.FormattedText
                hechos["radio"] += 1
            except Exception as e:
                hechos["err"].append(f"radio {e}")

    # ---------------------------------------------------------------- coordenadas
    def puntos_x():
        pts = []
        if not solo_circulos:
            for c, s in lineas_vis:
                a, b = s.StartPoint, s.EndPoint
                if abs(a.X - b.X) <= tol and abs(a.Y - b.Y) > tol:       # arista vertical
                    pts.append((a.X, ("p", c, a)))
        for c, s in circ_vis:
            pts.append((s.Geometry.Center.X, ("c", c, None)))
        return pts

    def puntos_y():
        pts = []
        if not solo_circulos:
            for c, s in lineas_vis:
                a, b = s.StartPoint, s.EndPoint
                if abs(a.Y - b.Y) <= tol and abs(a.X - b.X) > tol:       # arista horizontal
                    pts.append((a.Y, ("p", c, a)))
        for c, s in circ_vis:
            pts.append((s.Geometry.Center.Y, ("c", c, None)))
        return pts

    def intent(item):
        kind, c, pt = item
        if kind == "c":
            return sheet.CreateGeometryIntent(c, 57860)                 # centro
        return sheet.CreateGeometryIntent(c, pt)

    def conjunto(pts, tipo, lugar, excluir=()):
        grupos = _agrupar(pts, tol * 2)
        if excluir and grupos:
            grupos = [grupos[0]] + [g for g in grupos[1:] if all(abs(g[0] - e) > tol * 4 for e in excluir)]
        if len(grupos) < 2:
            return 0
        sep = 0.36                                  # 3,6 mm de hoja entre textos
        filtrados = [grupos[0]]
        for g in grupos[1:]:
            if g[0] - filtrados[-1][0] >= sep:
                filtrados.append(g)
            elif g is grupos[-1] and len(filtrados) > 1:
                filtrados[-1] = g                  # conservar el extremo
        grupos = filtrados
        if len(grupos) > max_ordenadas:
            # Conservar extremos y los primeros intermedios.
            grupos = grupos[:max_ordenadas - 1] + grupos[-1:]
        col = app.TransientObjects.CreateObjectCollection()
        for v, items in grupos:
            # Preferir aristas sobre centros (más robusto para la intención geométrica).
            items = sorted(items, key=lambda it: it[0] != "p")
            ok = False
            for it in items:
                try:
                    col.Add(intent(it))
                    ok = True
                    break
                except Exception:
                    continue
            if not ok:
                continue
        if col.Count < 2:
            return 0
        try:
            od.Add(col, lugar, tipo)
            usados.setdefault(tipo, []).extend(g[0] for g in grupos)
            return col.Count - 1
        except Exception as e:
            hechos["err"].append(f"ord {e}")
            return 0

    usados = {}
    if horizontal:
        hechos["ord_h"] = conjunto(puntos_x(), 60162, tg.CreatePoint2d(cx, cy + hh + 0.7 if lado_h == "arriba" else cy - hh - 0.7), excluir_x)
    if vertical:
        hechos["ord_v"] = conjunto(puntos_y(), 60163, tg.CreatePoint2d(cx - hw - 0.7 if lado_v == "izq" else cx + hw + 0.7, cy), excluir_y)
    hechos["xs"] = usados.get(60162, [])
    hechos["ys"] = usados.get(60163, [])
    return hechos


# ------------------------------------------------------------------ superposiciones
DIAG = []
def _caja(rb, m=0.1):
    return (rb.MinPoint.X - m, rb.MinPoint.Y - m, rb.MaxPoint.X + m, rb.MaxPoint.Y + m)


def _choca(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _vista_de(dim):
    try:
        return dim.Intent.Geometry.Parent.Name
    except Exception:
        return None


def resolver_superposiciones(app, sheet, zona_mm, obstaculos_mm=()):
    """Mueve los textos de diámetros y radios que se superponen con otras cotas, con otras vistas
    o con textos fijos; si no hay lugar, borra la cota. Devuelve (movidas, borradas, quedan)."""
    tg = app.TransientGeometry
    zona = tuple(v / 10 for v in zona_mm)
    vistas = {}
    for i in range(1, sheet.DrawingViews.Count + 1):
        v = sheet.DrawingViews.Item(i)
        vistas[v.Name] = (v.Position.X - v.Width / 2, v.Position.Y - v.Height / 2,
                          v.Position.X + v.Width / 2, v.Position.Y + v.Height / 2)
    fijos = [tuple(x / 10 for x in o) for o in obstaculos_mm]
    gn = sheet.DrawingNotes.GeneralNotes                   # textos propios (títulos, notas, globos)
    for i in range(1, gn.Count + 1):
        try:
            fijos.append(_caja(gn.Item(i).RangeBox, 0.03))
        except Exception:
            pass
    dims = []
    gd = sheet.DrawingDimensions.GeneralDimensions
    for i in range(1, gd.Count + 1):
        dims.append((gd.Item(i), True))
    od = sheet.DrawingDimensions.OrdinateDimensions
    for i in range(1, od.Count + 1):
        dims.append((od.Item(i), False))
    info = []
    for d, general in dims:
        circ = None
        try:
            seg = d.Intent.Geometry.Segments.Item(1)
            if general and seg.GeometryType in (CIRCULO, ARCO):
                g = seg.Geometry
                circ = (g.Center.X, g.Center.Y, g.Radius)
        except Exception:
            pass
        info.append({"d": d, "circ": circ, "vista": _vista_de(d), "vivo": True})

    def caja(it):
        return _caja(it["d"].Text.RangeBox)

    def conflicto(it, cj, propia=False):
        if propia and it["vista"] in vistas and _choca(cj, vistas[it["vista"]]):
            return True
        if not (zona[0] <= cj[0] and cj[2] <= zona[2] and zona[1] <= cj[1] and cj[3] <= zona[3]):
            return True
        for nom, vb in vistas.items():
            if nom != it["vista"] and _choca(cj, vb):
                return True
        if any(_choca(cj, f) for f in fijos):
            return True
        for ot in info:
            if ot is not it and ot["vivo"] and _choca(cj, caja(ot)):
                return True
        return False

    movidas = borradas = 0

    def recrear(it, x, y):
        """Borra la cota y la vuelve a crear con el texto en (x, y) [cm]; devuelve True si quedó."""
        d = it["d"]
        curva, ft = d.Intent.Geometry, d.Text.FormattedText
        radio = d.Text.Text.lstrip("0123456789 x").startswith("R")
        d.Delete()
        it["vivo"] = False
        try:
            intent = sheet.CreateGeometryIntent(curva)
            p = tg.CreatePoint2d(x, y)
            nd = gd.AddRadius(p, intent) if radio else gd.AddDiameter(p, intent)
            nd.Text.FormattedText = ft
        except Exception:
            return False
        it["d"], it["vivo"] = nd, True
        return True

    def candidatos(it):
        cx, cy, r = it["circ"]
        vb = vistas.get(it["vista"])
        out = []
        for k in range(24):
            a = math.radians(45 + 15 * k)
            ca, sa = math.cos(a), math.sin(a)
            if vb:
                ts = []
                if abs(ca) > 1e-6:
                    ts.append(((vb[2] if ca > 0 else vb[0]) - cx) / ca)
                if abs(sa) > 1e-6:
                    ts.append(((vb[3] if sa > 0 else vb[1]) - cy) / sa)
                pos = [x for x in ts if x > 0]
                if pos:
                    for extra in (0.5, 1.0, 1.6, 2.4, 3.4, 4.5):
                        out.append((min(pos) + extra, True, ca, sa))
            for extra in (0.6, 1.2):
                out.append((r + extra + 50, False, ca, sa))   # dentro de la vista: último recurso
        out.sort()
        return [(t - 50 if not fuera else t, fuera, ca, sa) for t, fuera, ca, sa in out]

    for it in info:
        if not it["vivo"] or it["circ"] is None:
            continue
        if not conflicto(it, caja(it), propia=True):
            continue
        cx, cy, _ = it["circ"]
        o = it["d"].Text.Origin
        x0, y0 = o.X, o.Y
        ok = False
        for t, fuera, ca, sa in candidatos(it):
            if not recrear(it, cx + t * ca, cy + t * sa):
                break
            if not conflicto(it, caja(it), propia=fuera):
                ok = True
                break
        if ok:
            movidas += 1
        else:
            # Sin lugar libre en ninguna posición: se quita la cota para no superponer textos.
            if it["vivo"]:
                it["d"].Delete()
                it["vivo"] = False
            borradas += 1
    # Ordenadas que siguen chocando entre sí: se borra la de menor prioridad (la segunda).
    for it in info:
        if it["vivo"] and it["circ"] is None:
            cj = caja(it)
            for ot in info:
                if ot is not it and ot["vivo"] and _choca(cj, caja(ot)):
                    try:
                        ot["d"].Delete()
                        ot["vivo"] = False
                        borradas += 1
                    except Exception:
                        pass
    # Pasada final: ninguna ordenada (salvo el origen "0") puede pisar otra cota, otra vista o un texto.
    for it in info:
        if it["vivo"] and it["circ"] is None and conflicto(it, caja(it)):
            cj = caja(it)
            mot = [n for n, vb in vistas.items() if n != it["vista"] and _choca(cj, vb)]
            mot += ["fijo" for f in fijos if _choca(cj, f)]
            mot += [ot["d"].Text.Text for ot in info if ot is not it and ot["vivo"] and _choca(cj, caja(ot))]
            DIAG.append((it["d"].Text.Text, it["vista"], [round(v, 2) for v in cj], mot))
            try:
                if it["d"].Text.Text.strip() == "0":
                    continue
                it["d"].Delete()
                it["vivo"] = False
                borradas += 1
            except Exception:
                pass
    quedan = sum(1 for it in info if it["vivo"] and conflicto(it, caja(it)))
    return movidas, borradas, quedan


def diametros_perfil(app, sheet, vista, max_n=6):
    """Diámetros de escalones en una vista de perfil con el eje vertical: cota lineal horizontal entre
    las dos generatrices simétricas de cada tramo, con prefijo Ø, apiladas sobre la vista."""
    tg = app.TransientGeometry
    cx = vista.Position.X
    top = vista.Position.Y + vista.Height / 2
    verticales = []
    for c, s, tipo, oculta in segmentos(vista, ocultas=False):
        if tipo not in LINEAS:
            continue
        a, b = s.StartPoint, s.EndPoint
        if abs(a.X - b.X) < 1e-3 and abs(a.Y - b.Y) > 0.05:
            verticales.append((a.X, min(a.Y, b.Y), max(a.Y, b.Y), c))
    # Sólo generatrices de silueta: ninguna otra vertical más afuera, del mismo lado, en su tramo.
    def silueta(v):
        x, ya, yb, _ = v
        lado = 1 if x > cx else -1
        for x2, y2a, y2b, _ in verticales:
            if (x2 - x) * lado > 0.02 and min(yb, y2b) - max(ya, y2a) > 0.05:
                return False
        return True
    verticales = [v for v in verticales if silueta(v)]
    esc = vista.Scale
    pares = []
    for i, (x1, y1a, y1b, c1) in enumerate(verticales):
        for x2, y2a, y2b, c2 in verticales[i + 1:]:
            if abs(x2 - x1) < 0.05:
                continue
            if abs((x1 + x2) / 2 - cx) > 0.03:              # no simétricas respecto del eje
                continue
            ya, yb = max(y1a, y2a), min(y1b, y2b)
            if yb - ya < 0.05:                               # sin tramo común
                continue
            pares.append((abs(x2 - x1) / esc * 10, yb - ya, (ya + yb) / 2, c1, c2))
    # Agrupar diámetros a menos de 1 mm (chaflanes, transiciones): queda el tramo más largo.
    pares.sort(key=lambda t: t[0])
    grupos = []
    for p_ in pares:
        if grupos and p_[0] - grupos[-1][-1][0] < 1.0:
            grupos[-1].append(p_)
        else:
            grupos.append([p_])
    elegidos = [max(g, key=lambda t: t[1]) for g in grupos]
    elegidos = sorted(elegidos, key=lambda t: -t[1])[:max_n]
    hechos = 0
    elegidos.sort(key=lambda t: t[0])                       # el menor más cerca de la vista
    for k, (dmm, largo, ymid, c1, c2) in enumerate(elegidos):
        p = tg.CreatePoint2d(cx, top + 0.8 + 0.75 * k)
        try:
            d = sheet.DrawingDimensions.GeneralDimensions.AddLinear(
                p, sheet.CreateGeometryIntent(c1), sheet.CreateGeometryIntent(c2), 60162)
            d.Text.FormattedText = "Ø" + d.Text.FormattedText
            hechos += 1
        except Exception:
            pass
    return hechos
