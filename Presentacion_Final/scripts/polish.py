# Pulido final del .pptx construido con el MCP: estilos, notas del orador y numeración.
import sys, os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE_TYPE
sys.path.insert(0, os.path.dirname(__file__))
from slides import S

NAVY = RGBColor(0x0F, 0x27, 0x40); BLUE = RGBColor(0x1F, 0x6F, 0xB2); ORANGE = RGBColor(0xE8, 0x77, 0x2E)
GRAPH = RGBColor(0x2B, 0x34, 0x40); GREEN = RGBColor(0x2E, 0x9E, 0x5B); AMBER = RGBColor(0xE0, 0xA5, 0x26)
RED = RGBColor(0xC8, 0x42, 0x3B); LG = RGBColor(0xF3, 0xF5, 0xF8); ALT = RGBColor(0xE9, 0xEE, 0xF4); WHITE = RGBColor(255, 255, 255)
DG = RGBColor(0x6B, 0x75, 0x80)
FONT = "Segoe UI"
src, dst = sys.argv[1], sys.argv[2]
prs = Presentation(src)
spec = {s["n"]: s for s in S}
total = len(prs.slides)

def inch(v): return v / 914400

def no_line(sh):
    try:
        sh.line.fill.background()
    except Exception:
        pass
    sp = sh._element.spPr if hasattr(sh._element, "spPr") else None
    # quitar sombra/estilo heredado
    style = sh._element.find('{http://schemas.openxmlformats.org/presentationml/2006/main}style')
    if style is not None:
        sh._element.remove(style)

def set_font(tf, size=None, color=None, bold=None, name=FONT):
    for p in tf.paragraphs:
        for r in p.runs:
            r.font.name = name
            if size: r.font.size = Pt(size)
            if color is not None: r.font.color.rgb = color
            if bold is not None: r.font.bold = bold

def status_color(t):
    t = t.upper()
    if "NO VERIFICA" in t: return RED
    if "CAD-FEM" in t or "FEM PEND" in t and "VERIFICA" not in t: return RGBColor(0x7A, 0x87, 0x94)
    if "OPTIMIZ" in t: return BLUE
    if "PENDIENTE" in t or "REVISAR" in t: return AMBER
    if "VERIFICA" in t: return GREEN
    return DG

def style_table(tbl, status_col=None):
    # anchos de columna proporcionales al contenido
    ncol = len(tbl.columns); total_w = sum(c.width for c in tbl.columns)
    lens = []
    for ci in range(ncol):
        m = max(len(tbl.cell(ri, ci).text) for ri in range(len(tbl.rows)))
        lens.append(max(6, min(m, 40)) ** 0.85)
    for ci in range(ncol):
        tbl.columns[ci].width = int(total_w * lens[ci] / sum(lens))
    for ri, row in enumerate(tbl.rows):
        for ci, cell in enumerate(row.cells):
            cell.margin_left = cell.margin_right = Inches(0.07)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = NAVY
                set_font(cell.text_frame, color=WHITE, bold=True)
            else:
                cell.fill.fore_color.rgb = ALT if ri % 2 == 0 else WHITE
                set_font(cell.text_frame, color=GRAPH, bold=(ci == 0))
                if status_col is not None and ci == status_col:
                    set_font(cell.text_frame, color=status_color(cell.text_frame.text), bold=True)

for idx, slide in enumerate(prs.slides):
    n = idx + 1
    s = spec.get(n, {})
    for sh in list(slide.shapes):
        top = inch(sh.top or 0); left = inch(sh.left or 0); h = inch(sh.height or 0); w = inch(sh.width or 0)
        if sh.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE:
            no_line(sh)
            tf = sh.text_frame if sh.has_text_frame else None
            txt = tf.text if tf else ""
            if abs(top - 6.2) < 0.05 and w > 10 and txt:  # barra de interpretación
                sh.fill.solid(); sh.fill.fore_color.rgb = LG
                tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
                tf.margin_left = Inches(0.25); tf.margin_right = Inches(0.2)
                p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
                body = txt
                for r in list(p.runs): r._r.getparent().remove(r._r)
                r0 = p.add_run(); r0.text = "Interpretación física  "; r0.font.bold = True; r0.font.color.rgb = ORANGE; r0.font.size = Pt(13); r0.font.name = FONT
                r1 = p.add_run(); r1.text = body; r1.font.color.rgb = NAVY; r1.font.size = Pt(13); r1.font.name = FONT
                # acento lateral
                acc = slide.shapes.add_shape(1, sh.left, sh.top, Inches(0.08), sh.height)
                acc.fill.solid(); acc.fill.fore_color.rgb = ORANGE; no_line(acc)
            elif txt and h <= 1.2 and n > 1:  # sellos de estado / encabezados
                tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.word_wrap = True
                tf.margin_left = tf.margin_right = Inches(0.08)
                for p in tf.paragraphs: p.alignment = PP_ALIGN.CENTER
                set_font(tf, size=13 if h <= 0.62 else 15, color=WHITE, bold=True)
        elif sh.shape_type == MSO_SHAPE_TYPE.TEXT_BOX:
            tf = sh.text_frame; tf.word_wrap = True
            txt = tf.text
            if abs(top - 1.08) < 0.03 and "  |  " in txt:  # etiqueta + objetivo
                tag, obj = txt.split("  |  ", 1)
                p = tf.paragraphs[0]
                for r in list(p.runs): r._r.getparent().remove(r._r)
                r0 = p.add_run(); r0.text = tag + "   "; r0.font.bold = True; r0.font.color.rgb = ORANGE; r0.font.size = Pt(13); r0.font.name = FONT
                r1 = p.add_run(); r1.text = "Objetivo: " + obj; r1.font.color.rgb = BLUE; r1.font.size = Pt(15); r1.font.italic = True; r1.font.name = FONT
            elif txt.startswith("▸"):  # resultados
                for p in tf.paragraphs:
                    p.space_after = Pt(3)
                    t = p.text
                    for r in list(p.runs): r._r.getparent().remove(r._r)
                    ra = p.add_run(); ra.text = "▸ "; ra.font.color.rgb = ORANGE; ra.font.size = Pt(15); ra.font.name = FONT; ra.font.bold = True
                    body = t[1:].lstrip()
                    rb = p.add_run(); rb.text = body; rb.font.size = Pt(15); rb.font.name = FONT; rb.font.color.rgb = GRAPH
        elif sh.has_table:
            tbl = sh.table
            hdr = [c.text for c in tbl.rows[0].cells]
            sc = hdr.index("Estado") if "Estado" in hdr else None
            if "Tipo" in hdr and "Consecuencia para el diseño" in hdr: sc = 1
            style_table(tbl, sc)
    # numeración
    if n > 1:
        tb = slide.shapes.add_textbox(Inches(11.9), Inches(7.08), Inches(1.0), Inches(0.3))
        p = tb.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.RIGHT
        r = p.add_run(); r.text = f"{n} / {total}"; r.font.size = Pt(10); r.font.color.rgb = DG; r.font.name = FONT
    # notas del orador
    if s.get("notes"):
        notes = s["notes"]
        slide.notes_slide.notes_text_frame.text = notes

# reemplazo de figuras corregidas y reubicación
from PIL import Image as _I
FIGD = "C:/Users/kobac/OneDrive/Escritorio/Facultad/Mecanismos y elementos de maquinas/Trabajo Practico Integrador-20261110T200320Z-1-001/Trabajo Practico Integrador/Presentacion_Final/figuras/"
def pics(sl): return [sh for sh in sl.shapes if sh.shape_type == MSO_SHAPE_TYPE.PICTURE]
def swap(sl_i, pi, fname, left=None, top=None, width=None):
    pic = pics(prs.slides[sl_i])[pi]
    rId = pic._element.blipFill.find('{http://schemas.openxmlformats.org/drawingml/2006/main}blip').get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
    if fname:
        part = prs.slides[sl_i].part.related_part(rId)
        part._blob = open(FIGD + fname, "rb").read()
        im = _I.open(FIGD + fname); ar = im.width / im.height
    else:
        ar = pic.width / pic.height
    if width is not None: pic.width = Inches(width)
    pic.height = int(pic.width / ar)
    if left is not None: pic.left = Inches(left)
    if top is not None: pic.top = Inches(top)
swap(32, 0, "f33_motorA1.png")
swap(33, 0, "f34_correa.png")
swap(47, 0, "f48_failsafe.png", 0.45, 1.7, 3.55)
swap(47, 1, None, 4.05, 2.3, 3.1)
for sh in prs.slides[47].shapes:
    if sh.has_text_frame and sh.text_frame.text.startswith("Corte A-A"):
        sh.left = Inches(4.05); sh.top = Inches(4.2); sh.width = Inches(3.1)
for sh in prs.slides[51].shapes:
    if sh.has_text_frame and sh.text_frame.text.startswith("▸"):
        set_font(sh.text_frame, size=16)
        for p in sh.text_frame.paragraphs: p.space_after = Pt(8)
# portada: subtítulo más corto
for sh in prs.slides[0].shapes:
    if sh.has_text_frame and sh.text_frame.text.startswith("Manipulador de 4"):
        ps = sh.text_frame.paragraphs
        ps[1].runs[0].text = "Dimensionamiento · verificación · validación"
        for r in ps[1].runs[1:]: r.text = ""
prs.save(dst)
print("polished", total)
