"""Planos de conjunto y subconjunto IRAM (A3 horizontal): vistas, corte, globos y lista de piezas."""
from pathlib import Path
import math
from iram import Hoja, escala_para, caja_modelo, etiqueta_escala, ROT_W, ROT_H
from catalogo import COMERCIALES

LINEAS = (5250, 5251)


def _segmentos_visibles(curvas):
    out = []
    for i in range(1, curvas.Count + 1):
        c = curvas.Item(i)
        for j in range(1, c.Segments.Count + 1):
            s = c.Segments.Item(j)
            if s.Visible and not s.HiddenLine:
                out.append((c, s))
    return out


def _punto_medio(s):
    t = s.GeometryType
    g = s.Geometry
    if t in LINEAS:
        a, b = s.StartPoint, s.EndPoint
        return (a.X + b.X) / 2, (a.Y + b.Y) / 2
    if t == 5252:
        return g.Center.X + g.Radius, g.Center.Y
    if t == 5253:
        a = g.StartAngle + g.SweepAngle / 2
        return g.Center.X + g.Radius * math.cos(a), g.Center.Y + g.Radius * math.sin(a)
    try:
        a, b = s.StartPoint, s.EndPoint
        return (a.X + b.X) / 2, (a.Y + b.Y) / 2
    except Exception:
        return None


def _ajustar_iso(iso, si, ancho_mm, alto_mm):
    """Agranda la perspectiva a la mayor escala normalizada que entra en la caja, según su tamaño real."""
    try:
        w_real = iso.Width * 10 / si
        h_real = iso.Height * 10 / si
        nueva = escala_para(w_real, h_real, ancho_mm, alto_mm)
        if nueva > si:
            iso.Scale = nueva
            return nueva
    except Exception as e:
        print("  iso error", e, flush=True)
    return si


def envolvente(hoja, vista, horizontal=True, vertical=True, sep=1.0):
    """Cotas totales (alto y ancho) entre las aristas extremas visibles de la vista."""
    sh, tg = hoja.sh, hoja.tg
    gd = sh.DrawingDimensions.GeneralDimensions
    ext = {}
    for c, s in _segmentos_visibles(vista.DrawingCurves):
        if s.GeometryType not in LINEAS:
            continue
        for p in (s.StartPoint, s.EndPoint):
            for k, val, mejor in (("l", p.X, min), ("r", p.X, max), ("b", p.Y, min), ("t", p.Y, max)):
                if k not in ext or mejor(val, ext[k][0]) == val and val != ext[k][0]:
                    ext[k] = (val, c, p)
    n = 0
    cx, cy, hw, hh = vista.Position.X, vista.Position.Y, vista.Width / 2, vista.Height / 2
    try:
        if horizontal and "l" in ext and "r" in ext:
            dm = gd.AddLinear(tg.CreatePoint2d(cx, cy - hh - sep), sh.CreateGeometryIntent(ext["l"][1], ext["l"][2]),
                              sh.CreateGeometryIntent(ext["r"][1], ext["r"][2]), 60162)
            if not 0.5 * vista.Width / vista.Scale < dm.ModelValue < 1.03 * vista.Width / vista.Scale:   # tomó una arista ajena: se descarta
                dm.Delete()
            else:
                n += 1
    except Exception:
        pass
    try:
        if vertical and "b" in ext and "t" in ext:
            dm = gd.AddLinear(tg.CreatePoint2d(cx + hw + sep, cy), sh.CreateGeometryIntent(ext["b"][1], ext["b"][2]),
                              sh.CreateGeometryIntent(ext["t"][1], ext["t"][2]), 60163)
            if not 0.5 * vista.Height / vista.Scale < dm.ModelValue < 1.03 * vista.Height / vista.Scale:
                dm.Delete()
            else:
                n += 1
    except Exception:
        pass
    return n


def hojas_ocurrencias(asm_doc):
    """Ocurrencias hoja (piezas) y subconjuntos de primer nivel, agrupados por archivo."""
    grupos = {}

    def walk(occs, nivel, tope):
        for i in range(1, occs.Count + 1):
            o = occs.Item(i)
            if o.Suppressed or not o.Visible:
                continue
            f = Path(o.Definition.Document.FullFileName).name
            if o.DefinitionDocumentType == 12291 and nivel < tope and f not in COMERCIALES:
                walk(o.SubOccurrences, nivel + 1, tope)
            else:
                grupos.setdefault(f, []).append(o)

    return grupos, walk


def curvas_de(vista, occ):
    """DrawingView.DrawingCurves(occ): con late binding hay que invocar el método explícitamente."""
    import win32com.client
    ole = vista._oleobj_
    r = ole.Invoke(ole.GetIDsOfNames("DrawingCurves"), 0, 2, True, occ)
    return win32com.client.Dispatch(r)


def globos(hoja, vista, items, radio=4.0, anillo=14.0, zona=None):
    """Globos de posición (IRAM 4508): círculo con número, línea de referencia y punto en la pieza.

    items: [(pos, occ_list)]. Se reparten alrededor de la vista según el ángulo del punto tomado.
    """
    tg = hoja.tg
    cx, cy = vista.Position.X * 10, vista.Position.Y * 10
    hw, hh = vista.Width * 5, vista.Height * 5
    objetivos = []
    for pos, occs in items:
        punto = None
        for o in occs:
            try:
                segs = _segmentos_visibles(curvas_de(vista, o))
            except Exception:
                segs = []
            # Preferir un segmento largo, alejado del centro (más legible).
            mejores = []
            for c, s in segs:
                pm = _punto_medio(s)
                if pm is None:
                    continue
                try:
                    L = s.Geometry.Length if hasattr(s.Geometry, "Length") else 0
                except Exception:
                    L = 0
                mejores.append((pm, L))
            if mejores:
                mejores.sort(key=lambda t: -t[1])
                punto = mejores[0][0]
                break
        if punto is None:
            continue
        objetivos.append((pos, punto[0] * 10, punto[1] * 10))
    hechos = [t[0] for t in objetivos]
    # Posiciones sobre un rectángulo alrededor de la vista, ordenadas por ángulo.
    rx, ry = hw + anillo, hh + anillo
    colocados = []
    textos = []                                   # cajas [mm] de los textos ya escritos en la hoja
    gn = hoja.sh.DrawingNotes.GeneralNotes
    for i in range(1, gn.Count + 1):
        try:
            rb = gn.Item(i).RangeBox
            textos.append((rb.MinPoint.X * 10 - 1, rb.MinPoint.Y * 10 - 1, rb.MaxPoint.X * 10 + 1, rb.MaxPoint.Y * 10 + 1))
        except Exception:
            pass

    gdim = hoja.sh.DrawingDimensions.GeneralDimensions
    for i in range(1, gdim.Count + 1):
        try:
            rb = gdim.Item(i).Text.RangeBox
            textos.append((rb.MinPoint.X * 10 - 1, rb.MinPoint.Y * 10 - 1, rb.MaxPoint.X * 10 + 1, rb.MaxPoint.Y * 10 + 1))
        except Exception:
            pass

    def _ocupado(bx, by):
        if any(math.hypot(bx - qx, by - qy) < 2 * radio + 1.5 for qx, qy in colocados):
            return True
        return any(t[0] - radio < bx < t[2] + radio and t[1] - radio < by < t[3] + radio for t in textos)
    objetivos.sort(key=lambda t: math.atan2(t[2] - cy, t[1] - cx))
    for pos, tx, ty in objetivos:
        a = math.atan2(ty - cy, tx - cx)
        k = min(rx / max(abs(math.cos(a)), 1e-6), ry / max(abs(math.sin(a)), 1e-6))
        bx, by = cx + k * math.cos(a), cy + k * math.sin(a)
        # Evitar superposición: correr a lo largo del perímetro.
        intentos = 0
        while _ocupado(bx, by) and intentos < 100:
            a += 0.06
            k = min(rx / max(abs(math.cos(a)), 1e-6), ry / max(abs(math.sin(a)), 1e-6))
            bx, by = cx + k * math.cos(a), cy + k * math.sin(a)
            intentos += 1
        if zona:
            bx = min(max(bx, zona[0] + radio + 1), zona[2] - radio - 1)
            by = min(max(by, zona[1] + radio + 1), zona[3] - radio - 1)
        colocados.append((bx, by))
        d = math.hypot(tx - bx, ty - by) or 1
        ex, ey = bx + (tx - bx) / d * radio, by + (ty - by) / d * radio
        sk = hoja.sh.Sketches.Add()
        sk.Edit()
        sk.SketchCircles.AddByCenterRadius(hoja.p2(bx, by), radio / 10)
        sk.SketchLines.AddByTwoPoints(hoja.p2(ex, ey), hoja.p2(tx, ty))
        circ = sk.SketchCircles.AddByCenterRadius(hoja.p2(tx, ty), 0.05)
        sk.ExitEdit()
        hoja.texto(bx, by, str(pos), 3.5, True, centro=True, medio=True)
    return hechos


def corte(hoja, vista, posicion, horizontal=True, nombre="A", escala=None, estilo=32257):
    """Vista en corte por el centro de 'vista' (línea horizontal o vertical)."""
    tg = hoja.tg
    cx, cy = vista.Position.X, vista.Position.Y
    if horizontal:
        a, b = tg.CreatePoint2d(cx - vista.Width / 2 - 0.5, cy), tg.CreatePoint2d(cx + vista.Width / 2 + 0.5, cy)
    else:
        a, b = tg.CreatePoint2d(cx, cy - vista.Height / 2 - 0.5), tg.CreatePoint2d(cx, cy + vista.Height / 2 + 0.5)
    sk = vista.Sketches.Add()
    sk.Edit()
    sk.SketchLines.AddByTwoPoints(sk.SheetToSketchSpace(a), sk.SheetToSketchSpace(b))
    sk.ExitEdit()
    v = hoja.sh.DrawingViews.AddSectionView(vista, sk, hoja.p2(*posicion), estilo, escala or vista.Scale, True, nombre)
    return v


def plano_conjunto(app, spec, fecha, salida=None):
    """spec: codigo, titulo, modelo (.iam), filas [(pos,cant,denom,plano,material)], items_occ {pos: [occ]},
    vista ('x'/'-y'..., up), corte (bool), notas, escala."""
    from catalogo import PIEZAS
    modelo = app.Documents.Open(str(spec["modelo"]), False)
    dims = caja_modelo(modelo)
    drawing = app.Documents.Add(12292, spec["plantilla"], True)
    first = drawing.ActiveSheet
    hoja = Hoja(app, drawing, "A3", spec["codigo"])
    first.Delete()
    hoja.marco()
    from cotas import configurar_estilo
    configurar_estilo(drawing, 3.5)

    filas = spec["filas"]
    ytop_lista = hoja.y0 + ROT_H + 6.0 * (len(filas) + 1)
    zona_v = (hoja.x0 + 4, hoja.y0 + 4, hoja.x1 - ROT_W - 8, hoja.y1 - 4)
    ev, eu = spec.get("vista", ("-y", "z"))
    eye = {"x": (1, 0, 0), "-x": (-1, 0, 0), "y": (0, 1, 0), "-y": (0, -1, 0), "z": (0, 0, 1), "-z": (0, 0, -1)}
    ix = "xyz".index(ev.strip("-"))
    iu = "xyz".index(eu.strip("-"))
    ih = 3 - ix - iu
    w, h, d = dims[ih], dims[iu], dims[ix]
    notas = spec.get("notas", [])
    alto_notas = 5 * len(notas)
    W_ = zona_v[2] - zona_v[0] - 30
    H_ = zona_v[3] - zona_v[1] - 50 - alto_notas
    SEP = 24                                                    # separación entre vistas (mm de hoja)
    s = spec.get("escala") or escala_para(w + d, h + d, W_ - SEP, H_)
    # Si la lista de piezas es corta, la fila superior puede ocupar también la columna derecha
    # (sobre la lista); la perspectiva pasa entonces al hueco junto a la planta.
    sobre_lista = False
    if not spec.get("escala"):
        W2 = hoja.x1 - 6 - zona_v[0] - 30
        s2 = escala_para(w + d, h + d, W2 - SEP, H_)
        alto_fila = hoja.y1 - 4 - 16 - (ytop_lista + 12)
        if s2 > s and h * s2 <= alto_fila:
            s, sobre_lista = s2, True
    # Alzado/corte y planta a la izquierda; vista lateral a la derecha del alzado (método ISO E).
    xc = zona_v[0] + 18 + w * s / 2
    x_lat = xc + w * s / 2 + SEP + d * s / 2
    y_sup = zona_v[3] - 16 - h * s / 2
    y_inf = y_sup - h * s / 2 - 26 - d * s / 2
    # Planta abajo (método ISO E) y alzado o corte arriba.
    up_planta = tuple(-v for v in eye[ev])
    planta = hoja.vista_base(modelo, xc, y_inf, s, eye[eu], up_planta, 32258)
    drawing.Update2(True)
    if spec.get("corte", False):
        principal = corte(hoja, planta, (xc, y_sup), horizontal=True, nombre="A", estilo=32258)
        principal.ShowLabel = False
        hoja.texto(hoja.x0 + 4, hoja.y1 - 4,
                   "CORTE A-A  (arriba, izquierda)\nVISTA LATERAL  (arriba, derecha)\nPLANTA  (abajo)", 3.0, bold=True)
    else:
        principal = hoja.vista_proyectada(planta, xc, y_sup, 32258)
        hoja.texto(hoja.x0 + 4, hoja.y1 - 4,
                   "ALZADO  (arriba, izquierda)\nVISTA LATERAL  (arriba, derecha)\nPLANTA  (abajo)", 3.0, bold=True)
    drawing.Update2(True)
    lateral = hoja.vista_proyectada(principal, x_lat, y_sup, 32258)
    try:
        lateral.InheritSection = False
    except Exception:
        pass
    drawing.Update2(True)
    envolvente(hoja, principal, horizontal=True, vertical=True)
    envolvente(hoja, planta, horizontal=False, vertical=True)
    envolvente(hoja, lateral, horizontal=True, vertical=False)
    for v in (principal, planta, lateral):
        hoja.ejes(v)
    drawing.Update2(True)

    # Perspectiva en la columna derecha, sobre la lista de piezas.
    xr0, xr1 = hoja.x1 - ROT_W, hoja.x1
    disp_h = hoja.y1 - ytop_lista - 14
    if disp_h > 35 and not sobre_lista:
        diag = math.sqrt(w * w + h * h + d * d) * 0.85
        si = escala_para(diag, diag, ROT_W - 10, disp_h - 8)
        up = eye[eu]
        cam = (1, -1, 1) if eu == "z" else (1, 1, 1)
        iso = hoja.vista_base(modelo, (xr0 + xr1) / 2, ytop_lista + disp_h / 2 + 6, si, cam, up, 32259)
        si = _ajustar_iso(iso, si, ROT_W - 10, disp_h - 8)
        hoja.texto((xr0 + xr1) / 2, ytop_lista + 7, "Perspectiva isométrica  " + etiqueta_escala(si), 2.5, centro=True)
    else:
        # Lista larga: la perspectiva va en el hueco bajo la vista lateral, a la derecha de la planta.
        diag = math.sqrt(w * w + h * h + d * d) * 0.85
        cajas = [(xc + max(w, d) * s / 2 + 12, zona_v[1] + alto_notas + 10,
                  zona_v[2] - 4 if not sobre_lista else xr0 - 6, y_sup - h * s / 2 - 16)]
        if sobre_lista:                                     # columna derecha, entre la fila superior y la lista
            cajas.append((xr0 + 4, ytop_lista + 4, hoja.x1 - 4, y_sup - h * s / 2 - 16))
        mejor = None
        for c in cajas:
            if c[2] - c[0] > 30 and c[3] - c[1] > 30:
                si_ = escala_para(diag, diag, c[2] - c[0], c[3] - c[1] - 8)
                if mejor is None or si_ > mejor[0]:
                    mejor = (si_, c)
        if mejor:
            si, (bx0, by0, bx1, by1) = mejor
            up = eye[eu]
            cam = (1, -1, 1) if eu == "z" else (1, 1, 1)
            iso = hoja.vista_base(modelo, (bx0 + bx1) / 2, (by0 + by1) / 2 + 4, si, cam, up, 32259)
            si = _ajustar_iso(iso, si, bx1 - bx0, by1 - by0 - 8)
            hoja.texto((bx0 + bx1) / 2, max(by0 + 1, iso.Position.Y * 10 - iso.Height * 5 - 5), "Perspectiva isométrica  " + etiqueta_escala(si), 2.5, centro=True)
    drawing.Update2(True)

    # Globos en la vista principal (y los faltantes en la planta).
    occ_items = spec.get("items_occ", {})
    zona_g = (hoja.x0, hoja.y0, xr0 - 4, hoja.y1)
    pendientes = [(p, o) for p, o in occ_items.items()]
    hechos = globos(hoja, principal, pendientes, zona=zona_g)
    resto = [(p, o) for p, o in pendientes if p not in hechos]
    if resto:
        hechos += globos(hoja, planta, resto, zona=zona_g)
    n = len(hechos)
    ny = hoja.y0 + 3 + alto_notas
    for t in notas:
        hoja.texto(hoja.x0 + 3, ny, t, 2.5)
        ny -= 5
    from cotas import resolver_superposiciones
    zona_r = (hoja.x0, hoja.y0 + alto_notas + 2, (hoja.x1 - 2) if sobre_lista else (xr0 - 2), hoja.y1)
    sup = resolver_superposiciones(app, hoja.sh, zona_r)
    hoja.lista_piezas(filas)
    hoja.rotulo(spec["codigo"], spec["titulo"], etiqueta_escala(s), spec.get("material", "Según lista"), fecha,
                masa=spec.get("masa"))
    drawing.Update2(True)
    if salida:
        out = Path(salida)
        if out.exists():
            out.unlink()
        prior = app.SilentOperation
        app.SilentOperation = True
        try:
            drawing.SaveAs(str(out), False)
        finally:
            app.SilentOperation = prior
    return drawing, {"codigo": spec["codigo"], "escala": etiqueta_escala(s), "globos": n, "superpos": sup}
