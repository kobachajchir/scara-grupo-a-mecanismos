"""Planos IRAM (formatos IRAM 4504, rótulo IRAM 4508, método ISO E) con vistas nativas de Inventor.

Unidades de este módulo: mm. La API de Inventor trabaja en cm (se convierte en p2()).
"""
from pathlib import Path
from xml.sax.saxutils import escape
import math

ESCALAS = (5, 2, 1, 0.5, 0.4, 0.2, 0.1, 0.05, 0.04, 0.02)          # IRAM 4505 / ISO 5455
FORMATOS = {"A4": (210, 297), "A3": (420, 297)}
MARGEN_IZQ, MARGEN = 25, 10                            # IRAM 4504: archivo 25 mm, resto 10 mm
ROT_W, ROT_H = 175, 44                                  # rótulo IRAM 4508

INSTITUCION = "UNER - FCAL  |  Ingeniería Mecatrónica"
CATEDRA = "Mecanismos y Elementos de Máquinas 2026"
PROYECTO = "Robot SCARA RRPR - Grupo A"


def etiqueta_escala(s):
    if s >= 1:
        return f"{int(s) if s == int(s) else s}:1"
    inv = 1 / s
    return f"1:{int(round(inv)) if abs(inv - round(inv)) < 1e-6 else str(round(inv, 1)).replace('.', ',')}"


class Hoja:
    def __init__(self, app, drawing, formato, nombre):
        self.app, self.d, self.tg = app, drawing, app.TransientGeometry
        self.W, self.H = FORMATOS[formato]
        self.formato = formato
        size = 9993 if formato == "A4" else 9992            # kA4DrawingSheetSize, kA3DrawingSheetSize
        orient = 10243 if self.H > self.W else 10242      # portrait / landscape
        self.sh = drawing.Sheets.Add(size, orient, nombre)
        if abs(self.sh.Width * 10 - self.W) > .1:
            self.sh.Delete()
            self.sh = drawing.Sheets.Add(9986, orient, nombre, self.W / 10, self.H / 10)
        self.sh.Activate()
        try:
            st = drawing.StylesManager.ActiveStandardStyle
            for vt in (10503, 10502):                     # corte, detalle
                st.SetViewAnnotationDefaults(vt, "<DrawingViewName/>")
            st.SetViewLabelDefaults(10503, "", True, "CORTE <DrawingViewName/>-<DrawingViewName/>  (<DrawingViewScale/>)", False, False)
            st.SetViewLabelDefaults(10502, "", True, "DETALLE <DrawingViewName/>  (<DrawingViewScale/>)", False, False)
        except Exception:
            pass
        if self.sh.Border is not None:
            self.sh.Border.Delete()
        if self.sh.TitleBlock is not None:
            self.sh.TitleBlock.Delete()
        self._estilos = {}
        self.x0, self.y0, self.x1, self.y1 = MARGEN_IZQ, MARGEN, self.W - MARGEN, self.H - MARGEN

    # ---------------------------------------------------------------- primitivas
    def p2(self, x, y):
        return self.tg.CreatePoint2d(x / 10, y / 10)

    def estilo(self, size, bold=False):
        key = (size, bold)
        if key not in self._estilos:
            name = "IRAM_" + str(size).replace(".", "_") + ("B" if bold else "")
            try:
                ts = self.d.StylesManager.TextStyles.Item(name)
            except Exception:
                ts = self.d.StylesManager.TextStyles.Item(1).Copy(name)
            ts.Font = "Arial"
            ts.FontSize = size / 10
            ts.Italic = False
            try:
                ts.Bold = bold
            except Exception:
                pass
            self._estilos[key] = ts
        return self._estilos[key]

    def texto(self, x, y, txt, size=2.5, bold=False, centro=False, medio=False):
        """Texto con su esquina superior izquierda en (x, y); centrado si centro=True."""
        n = self.sh.DrawingNotes.GeneralNotes.AddFitted(
            self.p2(x, y), escape(str(txt)).replace("\n", "<Br/>"), self.estilo(size, bold))
        if centro or medio:
            rb = n.RangeBox
            w = (rb.MaxPoint.X - rb.MinPoint.X) * 10
            h = (rb.MaxPoint.Y - rb.MinPoint.Y) * 10
            nx = x - w / 2 if centro else x
            ny = y + h / 2 if medio else y
            n.Position = self.p2(nx, ny)
        return n

    def lineas(self, segs, grosor=None):
        sk = self.sh.Sketches.Add()
        sk.Edit()
        for a, b in segs:
            ln = sk.SketchLines.AddByTwoPoints(self.p2(*a), self.p2(*b))
            if grosor:
                try:
                    ln.LineWeight = grosor / 10
                except Exception:
                    pass
        sk.ExitEdit()
        return sk

    def rect(self, x0, y0, x1, y1, grosor=None):
        return self.lineas([((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))], grosor)

    # ---------------------------------------------------------------- marco y rótulo
    def marco(self):
        self.rect(self.x0, self.y0, self.x1, self.y1, grosor=0.7)
        # Marcas de centrado (IRAM 4504) en los cuatro lados.
        cx, cy = (self.x0 + self.x1) / 2, (self.y0 + self.y1) / 2
        self.lineas([((cx, 0), (cx, self.y0)), ((cx, self.H), (cx, self.y1)),
                     ((0, cy), (self.x0, cy)), ((self.W, cy), (self.x1, cy))], grosor=0.7)

    def simbolo_iso_e(self, cx, cy, k=1.0):
        """Símbolo del método ISO E (primer diedro): vista lateral del cono a la derecha del alzado."""
        sk = self.sh.Sketches.Add()
        sk.Edit()
        d1, d2, L = 5 * k, 2.5 * k, 6 * k
        # Alzado del tronco de cono (trapecio), a la izquierda.
        xa = cx - 7 * k
        pts = [(xa - L / 2, cy - d2 / 2), (xa + L / 2, cy - d1 / 2), (xa + L / 2, cy + d1 / 2), (xa - L / 2, cy + d2 / 2)]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            sk.SketchLines.AddByTwoPoints(self.p2(*a), self.p2(*b))
        # Vista lateral (dos circunferencias) a la derecha: método ISO E.
        xb = cx + 5 * k
        sk.SketchCircles.AddByCenterRadius(self.p2(xb, cy), d1 / 20)
        sk.SketchCircles.AddByCenterRadius(self.p2(xb, cy), d2 / 20)
        sk.ExitEdit()

    def rotulo(self, codigo, titulo, escala, material, fecha, hoja=(1, 1), revision="R03", masa=None,
               tolerancia="ISO 2768-m", acabado="Ra 3,2 salvo indicación", dibujo="Grupo A"):
        x1, y0 = self.x1, self.y0
        xr = x1 - ROT_W
        y1 = y0 + ROT_H
        self.rect(xr, y0, x1, y1, grosor=0.7)
        # Columna izquierda (55 mm): responsables.
        xa = xr + 55
        filas = [y1 - 6, y1 - 12, y1 - 18, y1 - 24]
        self.lineas([((xa, y0), (xa, y1))] + [((xr, f), (xa, f)) for f in filas] +
                    [((xr + 15, y1), (xr + 15, y1 - 24)), ((xr + 40, y1), (xr + 40, y1 - 24))])
        self.texto(xr + 16, y1 - 1.2, "Nombre", 2)
        self.texto(xr + 41, y1 - 1.2, "Fecha", 2)
        for i, (rol, nom, fe) in enumerate([("Dibujó", dibujo, fecha), ("Revisó", "", ""), ("Aprobó", "", "")]):
            yy = y1 - 6 * (i + 1) - 1.2
            self.texto(xr + 1, yy, rol, 2)
            self.texto(xr + 16, yy, nom, 2)
            self.texto(xr + 41, yy, fe, 1.8)
        self.texto(xr + 1, y1 - 25, "Material:", 1.8)
        self.texto(xr + 1, y1 - 28.2, material, 2.2, True)
        self.lineas([((xr, y0 + 10), (xa, y0 + 10))])
        self.texto(xr + 1, y0 + 9.6, f"Tol. gral.: {tolerancia}", 1.8)
        self.texto(xr + 1, y0 + 6.6, f"Acabado: {acabado}", 1.8)
        if masa:
            self.texto(xr + 1, y0 + 3.6, f"Masa: {masa}", 1.8)
        # Bloque derecho (120 mm).
        yb = y1 - 9
        yc = y0 + 16
        self.lineas([((xa, yb), (x1, yb)), ((xa, yc), (x1, yc))])
        self.texto(xa + 1.5, y1 - 1.4, INSTITUCION, 2.2, True)
        self.texto(xa + 1.5, y1 - 5, CATEDRA + "  -  " + PROYECTO, 2)
        self.texto(xa + 2, yb - 2, "Denominación:", 1.8)
        self.texto(xa + 60, (yb + yc) / 2 - 1.5, titulo, 3.5, True, centro=True, medio=True)
        # Fila inferior: escala | método | unidad | número de plano | hoja/rev.
        cols = [xa, xa + 18, xa + 40, xa + 52, x1 - 18, x1]
        self.lineas([((c, y0), (c, yc)) for c in cols[1:-1]])
        self.texto(cols[0] + 1, yc - 1, "Escala", 1.8)
        self.texto((cols[0] + cols[1]) / 2, yc - 8, escala, 3.5, True, centro=True, medio=True)
        self.texto(cols[1] + 1, yc - 1, "Método ISO E", 1.6)
        self.simbolo_iso_e((cols[1] + cols[2]) / 2, y0 + 6, 0.9)
        self.texto(cols[2] + 1, yc - 1, "Unidad", 1.6)
        self.texto((cols[2] + cols[3]) / 2, yc - 8, "mm", 3, True, centro=True, medio=True)
        self.texto(cols[3] + 1, yc - 1, "Plano Nº", 1.8)
        self.texto((cols[3] + cols[4]) / 2, yc - 8.5, codigo, 5, True, centro=True, medio=True)
        self.texto(cols[4] + 1, yc - 1, "Hoja", 1.8)
        self.texto((cols[4] + cols[5]) / 2, yc - 5.5, f"{hoja[0]}/{hoja[1]}", 2.5, True, centro=True, medio=True)
        self.lineas([((cols[4], y0 + 7), (x1, y0 + 7))])
        self.texto(cols[4] + 1, y0 + 6.2, "Rev.", 1.8)
        self.texto((cols[4] + cols[5]) / 2 + 3, y0 + 4, revision, 2.5, True, centro=True, medio=True)
        return (xr, y0, x1, y1)

    def lista_piezas(self, filas, x1=None, y_base=None, alto_fila=6.0):
        """Lista de despiece sobre el rótulo (IRAM 4508): Pos | Cant | Denominación | Plano/Norma | Material.

        Se escribe de abajo hacia arriba, con el encabezado pegado al rótulo.
        """
        x1 = x1 or self.x1
        xr = x1 - ROT_W
        y = y_base or (self.y0 + ROT_H)
        cols = [xr, xr + 10, xr + 20, xr + 82, xr + 130, x1]
        ancho = [c2 - c1 for c1, c2 in zip(cols, cols[1:])]
        encabezado = ("Pos.", "Cant.", "Denominación", "Plano Nº / Norma", "Material")
        segs = []
        todas = [encabezado] + list(filas)
        for i, fila in enumerate(todas):
            ya = y + i * alto_fila
            yb = ya + alto_fila
            segs.append(((xr, yb), (x1, yb)))
            for c, txt, w in zip(cols, fila, ancho):
                size = 2.2 if i == 0 else 2.0
                txt = str(txt)
                while len(txt) > 4 and len(txt) * size * 0.52 > w - 1.5:
                    size -= 0.1
                    if size < 1.5:
                        txt = txt[:-1]
                        size = 1.5
                self.texto(c + 0.8, yb - 1.4, txt, round(size, 2), i == 0)
        ytop = y + len(todas) * alto_fila
        segs += [((c, y), (c, ytop)) for c in cols]
        self.lineas(segs)
        return ytop

    # ---------------------------------------------------------------- vistas
    def camara(self, eye, up):
        c = self.app.TransientObjects.CreateCamera()
        c.Eye = self.tg.CreatePoint(*[v * 100 for v in eye])
        c.Target = self.tg.CreatePoint(0, 0, 0)
        c.UpVector = self.tg.CreateUnitVector(*up)
        return c

    def vista_base(self, modelo, x, y, escala, eye, up, estilo=32257, opciones=None):
        # 32257 = líneas ocultas; 32258 = sin ocultas; 32259 = sombreado
        opts = self.app.TransientObjects.CreateNameValueMap()
        for k, v in (opciones or {}).items():
            opts.Add(k, v)
        v = self.sh.DrawingViews.AddBaseView(modelo, self.p2(x, y), escala, 10763, estilo, "",
                                            self.camara(eye, up), opts)
        v.ShowLabel = False
        return v

    def vista_proyectada(self, base, x, y, estilo=32257):
        v = self.sh.DrawingViews.AddProjectedView(base, self.p2(x, y), estilo)
        v.ShowLabel = False
        return v

    def ejes(self, vista):
        """Líneas de eje y marcas de centro automáticas (IRAM 4502, línea de trazo y punto)."""
        try:
            ok, s = vista.GetAutomatedCenterlineSettings()
        except Exception:
            try:
                s = vista.GetAutomatedCenterlineSettings()
                if isinstance(s, tuple):
                    s = s[-1]
            except Exception:
                return False
        for attr in ("ApplyToHoles", "ApplyToCylinders", "ApplyToRevolutions", "ApplyToFillets",
                     "ApplyToCircularPatterns", "ApplyToRectangularPatterns", "ApplyToPunches", "ApplyToWorkFeatures"):
            try:
                setattr(s, attr, attr not in ("ApplyToFillets", "ApplyToWorkFeatures", "ApplyToPunches"))
            except Exception:
                pass
        for attr in ("ProjectionNormalAxis", "ProjectionParallelAxis"):
            try:
                setattr(s, attr, True)
            except Exception:
                pass
        try:
            vista.SetAutomatedCenterlineSettings(s)
            return True
        except Exception:
            return False


def escala_para(ancho_mm, alto_mm, caja_w, caja_h):
    for s in ESCALAS:
        if ancho_mm * s <= caja_w and alto_mm * s <= caja_h:
            return s
    return ESCALAS[-1]


def caja_modelo(doc):
    rb = doc.ComponentDefinition.RangeBox
    mn, mx = rb.MinPoint, rb.MaxPoint
    return [(mx.X - mn.X) * 10, (mx.Y - mn.Y) * 10, (mx.Z - mn.Z) * 10]


EJES = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1), "-x": (-1, 0, 0), "-y": (0, -1, 0), "-z": (0, 0, -1)}


def orientacion_auto(dims):
    """Mira según el eje de menor extensión; el mayor queda horizontal y el intermedio vertical."""
    orden = sorted(range(3), key=lambda i: dims[i])
    nombres = "xyz"
    return nombres[orden[0]], nombres[orden[1]]


def proyectar(eje_vista, eje_arriba, dims):
    """Ancho y alto proyectados de la caja del modelo para una cámara dada."""
    i = "xyz".index(eje_vista.strip("-"))
    j = "xyz".index(eje_arriba.strip("-"))
    k = 3 - i - j
    return dims[k], dims[j], dims[i]   # ancho, alto, profundidad
