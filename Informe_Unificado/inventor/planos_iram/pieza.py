"""Plano de pieza A4 vertical IRAM: alzado, planta, lateral (método ISO E), perspectiva y cotas."""
from pathlib import Path
import math
import cotas
from iram import Hoja, ESCALAS, escala_para, caja_modelo, orientacion_auto, proyectar, EJES, etiqueta_escala, ROT_H

GAP = 18          # separación entre vistas para alojar cotas (mm)


def cotas_modelo(hoja, vista):
    """Recupera las cotas del modelo paralelas a la vista (cotas de diseño del boceto/operación)."""
    gd = hoja.sh.DrawingDimensions.GeneralDimensions
    try:
        en = gd.Retrieve(vista)
        return en.Count if en is not None else 0
    except Exception as e:
        return f"err {e}"


def curvas(vista):
    out = []
    dc = vista.DrawingCurves
    for i in range(1, dc.Count + 1):
        c = dc.Item(i)
        out.append(c)
    return out


def cotas_envolventes(hoja, vista, horizontal=True, vertical=True):
    """Cotas totales: entre las curvas extremas de la vista (izquierda-derecha, abajo-arriba)."""
    sh, tg = hoja.sh, hoja.tg
    gd = sh.DrawingDimensions.GeneralDimensions
    extremos = {"l": None, "r": None, "b": None, "t": None}
    for c in curvas(vista):
        try:
            rb = c.RangeBox
        except Exception:
            continue
        mn, mx = rb.MinPoint, rb.MaxPoint
        for key, val, better in (("l", mn.X, lambda a, b: a < b), ("r", mx.X, lambda a, b: a > b),
                                 ("b", mn.Y, lambda a, b: a < b), ("t", mx.Y, lambda a, b: a > b)):
            if extremos[key] is None or better(val, extremos[key][0] - (1e-4 if key in "lb" else -1e-4)):
                if extremos[key] is None or abs(val - extremos[key][0]) > 1e-4:
                    extremos[key] = (val, c)
    hechas = 0
    cx, cy = vista.Position.X, vista.Position.Y
    hw, hh = vista.Width / 2, vista.Height / 2
    if horizontal and extremos["l"] and extremos["r"]:
        try:
            a = sh.CreateGeometryIntent(extremos["l"][1])
            b = sh.CreateGeometryIntent(extremos["r"][1])
            gd.AddLinear(tg.CreatePoint2d(cx, cy + hh + 0.9), a, b, 60162)
            hechas += 1
        except Exception:
            pass
    if vertical and extremos["b"] and extremos["t"]:
        try:
            a = sh.CreateGeometryIntent(extremos["b"][1])
            b = sh.CreateGeometryIntent(extremos["t"][1])
            gd.AddLinear(tg.CreatePoint2d(cx - hw - 0.9, cy), a, b, 60163)
            hechas += 1
        except Exception:
            pass
    return hechas


def plano_pieza(app, spec, fecha, hoja_n=(1, 1), salida=None):
    """spec: codigo, titulo, modelo, material, [vista ('x','z' = mira por x, arriba z)], [notas], [escala]."""
    modelo = app.Documents.Open(str(spec["modelo"]), False)
    dims = caja_modelo(modelo)
    if spec.get("modo") == "engranaje":
        return plano_engranaje(app, spec, fecha, hoja_n, salida, modelo, dims)
    ev, eu = spec.get("vista") or orientacion_auto(dims)
    drawing = app.Documents.Add(12292, spec["plantilla"], True)
    first = drawing.ActiveSheet
    hoja = Hoja(app, drawing, "A4", spec["codigo"])
    first.Delete()
    for i in range(1, drawing.StylesManager.TextStyles.Count + 1):
        ts = drawing.StylesManager.TextStyles.Item(i)
        try:
            ts.Font = "Arial"
            ts.Italic = False
        except Exception:
            pass
    hoja.marco()

    zona = (hoja.x0, hoja.y0 + ROT_H + 4, hoja.x1, hoja.y1)        # área de dibujo
    ancho_util = zona[2] - zona[0] - 2 * GAP - 14
    alto_util = zona[3] - zona[1] - 2 * GAP - 30
    if spec.get("notas"):
        alto_util -= 6 * len(spec["notas"])
    def _escala(ev_, eu_):
        w_, h_, d_ = proyectar(ev_, eu_, dims)
        return escala_para(w_ + d_, h_ + d_, ancho_util, alto_util)
    if not spec.get("vista"):
        # Alternativa: eje mayor vertical (hoja A4 vertical); se elige la de mayor escala.
        horiz = "xyz"[3 - "xyz".index(ev) - "xyz".index(eu)]
        if _escala(ev, horiz) > _escala(ev, eu) * 1.01:
            eu = horiz
    w, h, d = proyectar(ev, eu, dims)
    s = spec.get("escala") or escala_para(w + d, h + d, ancho_util, alto_util)

    # Método ISO E: planta debajo del alzado, vista lateral izquierda a la derecha del alzado.
    x_alz = zona[0] + GAP + 8 + w * s / 2
    y_alz = zona[3] - 22 - h * s / 2
    x_lat = x_alz + w * s / 2 + GAP + d * s / 2
    y_pla = y_alz - h * s / 2 - GAP - d * s / 2

    eye = EJES["-" + ev if not ev.startswith("-") else ev[1:]]
    up = EJES[eu]
    alzado = hoja.vista_base(modelo, x_alz, y_alz, s, eye, up, spec.get("estilo", 32257))
    lateral = hoja.vista_proyectada(alzado, x_lat, y_alz)
    planta = hoja.vista_proyectada(alzado, x_alz, y_pla)
    drawing.Update2(True)

    # Perspectiva isométrica sombreada en el cuadrante libre (abajo a la derecha).
    iso = None
    if spec.get("iso", True):
        diag = math.sqrt(w * w + h * h + d * d) * 0.82
        y_notas = zona[1] + 6 * len(spec.get("notas", [])) + 8
        candidatos = []
        # A: columna derecha, debajo de la vista lateral.
        xa0, xa1 = x_alz + w * s / 2 + GAP / 2, zona[2] - 2
        ya0, ya1 = y_notas, y_alz - h * s / 2 - GAP / 2
        candidatos.append((xa0, ya0, xa1, ya1))
        # B: franja inferior, debajo de la planta.
        candidatos.append((zona[0] + 4, y_notas, zona[2] - 2, y_pla - d * s / 2 - 16))
        mejor = None
        for x0_, y0_, x1_, y1_ in candidatos:
            if x1_ - x0_ < 25 or y1_ - y0_ < 25:
                continue
            si_ = escala_para(diag, diag, x1_ - x0_ - 4, y1_ - y0_ - 10)
            if mejor is None or si_ > mejor[0]:
                mejor = (si_, (x0_ + x1_) / 2, (y0_ + y1_) / 2 + 3)
        if mejor:
            si, cx_iso, cy_iso = mejor
            iso = hoja.vista_base(modelo, cx_iso, cy_iso, si, (1, -1, 1) if eu == "z" else (1, 1, 1), up, 32259)
            iso_label = (cx_iso, cy_iso - iso.Height * 5 - 3, "Perspectiva isométrica  " + etiqueta_escala(si))
    drawing.Update2(True)

    info = {"codigo": spec["codigo"], "escala": etiqueta_escala(s), "cotas": {}, "ejes": {}}
    ejes_spec = spec.get("ejes", ("alzado", "planta", "lateral"))
    for nombre, v in (("alzado", alzado), ("planta", planta), ("lateral", lateral)):
        if nombre in ejes_spec:
            info["ejes"][nombre] = hoja.ejes(v)
    drawing.Update2(True)
    cotas.configurar_estilo(drawing)
    kw = dict(solo_circulos=spec.get("solo_circulos", False), radios=spec.get("radios", True))
    r_alz = cotas.acotar_vista(app, hoja.sh, alzado, True, True, **kw)
    # La planta agrega sólo las posiciones horizontales que el alzado no muestra; la lateral, las verticales.
    r_pla = cotas.acotar_vista(app, hoja.sh, planta, True, True, excluir_x=r_alz.get("xs", []), lado_h="abajo", **kw)
    r_lat = cotas.acotar_vista(app, hoja.sh, lateral, False, True, excluir_y=r_alz.get("ys", []), **kw)
    info["cotas"] = {k: {kk: vv for kk, vv in r.items() if kk not in ("xs", "ys")}
                     for k, r in (("alzado", r_alz), ("planta", r_pla), ("lateral", r_lat))}
    drawing.Update2(True)

    # Rótulos de vistas (IRAM: denominación de la vista sólo cuando no sigue el método; se rotula la perspectiva).
    if iso is not None:
        hoja.texto(min(max(iso_label[0], hoja.x0 + 22), hoja.x1 - 22), iso_label[1], iso_label[2], 2.5, centro=True)
    ny = zona[1] + 3 + 4.5 * len(spec.get("notas", []))
    for t in spec.get("notas", []):
        hoja.texto(hoja.x0 + 3, ny, t, 2.5)
        ny -= 4.5
    sup = cotas.resolver_superposiciones(app, hoja.sh, (hoja.x0, hoja.y0 + ROT_H + 1, hoja.x1, hoja.y1))
    hoja.rotulo(spec["codigo"], spec["titulo"], etiqueta_escala(s), spec.get("material", "-"), fecha,
                hoja=hoja_n, masa=spec.get("masa"))
    drawing.Update2(True)
    info["superpos"] = sup
    info["n_cotas"] = hoja.sh.DrawingDimensions.GeneralDimensions.Count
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
    return drawing, info


def _nueva_hoja(app, spec):
    drawing = app.Documents.Add(12292, spec["plantilla"], True)
    first = drawing.ActiveSheet
    hoja = Hoja(app, drawing, "A4", spec["codigo"])
    first.Delete()
    hoja.marco()
    return drawing, hoja


def _guardar(app, drawing, salida):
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


def plano_engranaje(app, spec, fecha, hoja_n, salida, modelo, dims):
    """Rueda dentada (IRAM 4529): vista frontal, corte A-A por el eje, vista lateral y perspectiva."""
    import ensamble
    media = [abs(dims[i] - (sum(dims) - dims[i]) / 2) for i in range(3)]
    ia = max(range(3), key=lambda i: media[i])
    otros = [i for i in range(3) if i != ia]
    D, L = max(dims[i] for i in otros), dims[ia]
    drawing, hoja = _nueva_hoja(app, spec)
    zona = (hoja.x0, hoja.y0 + ROT_H + 4, hoja.x1, hoja.y1)
    alto_notas = 6 * len(spec.get("notas", []))
    alto = zona[3] - zona[1] - alto_notas - 24 - GAP - 12
    ancho = (zona[2] - zona[0]) - 24 - GAP - 12
    s = spec.get("escala") or escala_para(2 * D, D + L, ancho, alto)
    x_f = zona[0] + 24 + D * s / 2
    y_f = zona[3] - 24 - D * s / 2
    y_c = y_f - D * s / 2 - GAP - L * s / 2
    eje = [0, 0, 0]
    eje[ia] = 1
    up = [0, 0, 0]
    up[otros[0]] = 1
    frente = hoja.vista_base(modelo, x_f, y_f, s, tuple(eje), tuple(up), 32258)
    drawing.Update2(True)
    seccion = ensamble.corte(hoja, frente, (x_f, y_c), horizontal=True, nombre="A", estilo=32258)
    drawing.Update2(True)
    seccion.ShowLabel = False
    hoja.texto(x_f, y_c - L * s / 2 - 6, "CORTE A-A  " + etiqueta_escala(s), 3.0, bold=True, centro=True)
    hoja.ejes(seccion)
    # Tercera vista: lateral exterior, a la derecha del corte (método ISO E).
    x_lat = x_f + D * s / 2 + GAP + D * s / 2
    lateral = hoja.vista_proyectada(seccion, x_lat, y_c, 32258)
    try:
        lateral.InheritSection = False
    except Exception:
        pass
    drawing.Update2(True)
    hoja.ejes(lateral)
    drawing.Update2(True)
    cotas.configurar_estilo(drawing)
    r1 = cotas.acotar_vista(app, hoja.sh, frente, False, False, solo_circulos=True, radios=False)
    r2 = cotas.acotar_vista(app, hoja.sh, seccion, True, True, radios=False, max_ordenadas=3)
    n_lat = cotas.diametros_perfil(app, hoja.sh, lateral)
    # Perspectiva: en el mayor espacio libre (a la derecha de la lateral, sobre ella o debajo del corte).
    diag = math.sqrt(D * D * 2 + L * L) * 0.82
    y_bajo = zona[1] + alto_notas + 8
    cajas = [(x_lat + D * s / 2 + 14, y_bajo, zona[2] - 6, zona[3] - 10),               # derecha
             (x_f + D * s / 2 + 18, y_c + L * s / 2 + 16, zona[2] - 6, zona[3] - 10),   # sobre la lateral
             (zona[0] + 6, y_bajo, zona[2] - 6, y_c - L * s / 2 - 14)]                  # debajo del corte
    mejor = None
    for c in cajas:
        cw, ch = c[2] - c[0], c[3] - c[1]
        if cw < 25 or ch < 25:
            continue
        si_ = escala_para(diag, diag, cw, ch - 8)
        if mejor is None or si_ > mejor[0]:
            mejor = (si_, c)
    si, c = mejor
    cx, cy = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2 + 3
    iso = hoja.vista_base(modelo, cx, cy, si, (1, 1, 1), tuple(eje), 32259)
    hoja.texto(cx, cy - iso.Height * 5 - 3, "Perspectiva isométrica  " + etiqueta_escala(si), 2.5, centro=True)
    ny = zona[1] + 3 + 4.5 * len(spec.get("notas", []))
    for t in spec.get("notas", []):
        hoja.texto(hoja.x0 + 3, ny, t, 2.5)
        ny -= 4.5
    sup = cotas.resolver_superposiciones(app, hoja.sh, (hoja.x0, hoja.y0 + ROT_H + 1, hoja.x1, hoja.y1))
    hoja.rotulo(spec["codigo"], spec["titulo"], etiqueta_escala(s), spec.get("material", "-"), fecha,
                hoja=hoja_n, masa=spec.get("masa"))
    drawing.Update2(True)
    _guardar(app, drawing, salida)
    info = {"codigo": spec["codigo"], "escala": etiqueta_escala(s),
            "superpos": sup, "cotas": {"frente": {k: v for k, v in r1.items() if k not in ("xs", "ys")},
                      "corte": {k: v for k, v in r2.items() if k not in ("xs", "ys")},
                      "lateral": {"diam": n_lat, "radio": 0, "ord_h": 0, "ord_v": 0, "err": []}}}
    return drawing, info


def exportar_pdf(app, drawing, pdf_path):
    pdf = app.ApplicationAddIns.ItemById("{0AC6FD96-2F4D-42CE-8BE0-8AEA580399E4}")
    ctx = app.TransientObjects.CreateTranslationContext()
    ctx.Type = 13059
    opts = app.TransientObjects.CreateNameValueMap()
    pdf.HasSaveCopyAsOptions(drawing, ctx, opts)
    for key, value in [("All_Color_AS_Black", 1), ("Remove_Line_Weights", 0), ("Vector_Resolution", 600), ("Sheet_Range", 14082)]:
        try:
            opts.SetValue(key, value)
        except Exception:
            opts.Add(key, value)
    data = app.TransientObjects.CreateDataMedium()
    data.FileName = str(Path(pdf_path).resolve())
    pdf.SaveCopyAs(drawing, ctx, opts, data)
