from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
import sys

NAVY = RGBColor(0x0F, 0x27, 0x40)
BLUE = RGBColor(0x1F, 0x6F, 0xB2)
ORANGE = RGBColor(0xE8, 0x77, 0x2E)
GRAY = RGBColor(0x6B, 0x75, 0x80)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
W, H = prs.slide_width, prs.slide_height

master = prs.slide_masters[0]
# master fonts
for ph in master.placeholders:
    pass

_tmp = prs.slides.add_slide(prs.slide_layouts[6])
import copy
def rect(shapes, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE):
    s = _tmp.shapes.add_shape(shape, x, y, w, h)
    s.fill.solid(); s.fill.fore_color.rgb = color
    s.line.fill.background()
    el = copy.deepcopy(s._element); shapes._spTree.append(el)
    return shapes[-1]
def _unused(shapes, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE):
    s = shapes.add_shape(shape, x, y, w, h)
    s.fill.solid(); s.fill.fore_color.rgb = color
    s.line.fill.background()
    s.shadow.inherit = False
    return s

def move_to_back(shapes, s):
    sp = s._element
    tree = sp.getparent()
    tree.remove(sp)
    tree.insert(2, sp)

# Layout 5 = "Title Only" -> content layout
lay = prs.slide_layouts[5]
band = rect(lay.shapes, 0, 0, W, Inches(0.95), NAVY)
move_to_back(lay.shapes, band)
acc = rect(lay.shapes, 0, Inches(0.95), W, Inches(0.06), ORANGE)
foot = _tmp.shapes.add_textbox(Inches(0.4), Inches(7.08), Inches(9), Inches(0.3))
p = foot.text_frame.paragraphs[0]
p.text = "SCARA RRPR 4 GdL · Grupo A · UNER–FCA · Mecanismos y Elementos de Máquinas · 2026"
p.font.size = Pt(10); p.font.color.rgb = GRAY; p.font.name = "Segoe UI"
lay.shapes._spTree.append(copy.deepcopy(foot._element))
line = rect(lay.shapes, Inches(0.4), Inches(7.05), W - Inches(0.8), Emu(9000), RGBColor(0xD5, 0xDA, 0xE1))
for ph in lay.placeholders:
    if ph.placeholder_format.type == 1 or ph.placeholder_format.idx == 0:  # title
        ph.left, ph.top, ph.width, ph.height = Inches(0.45), Inches(0.08), Inches(12.4), Inches(0.8)
        tf = ph.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        para = tf.paragraphs[0]
        para.alignment = PP_ALIGN.LEFT
        para.font.size = Pt(28); para.font.bold = True
        para.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF); para.font.name = "Segoe UI"
        # also set via lstStyle for robustness
        from pptx.oxml.ns import qn
        txBody = ph._element.txBody
        lst = txBody.find(qn('a:lstStyle'))
        from lxml import etree
        lvl = etree.SubElement(lst, qn('a:lvl1pPr'))
        lvl.set('algn', 'l')
        rpr = etree.SubElement(lvl, qn('a:defRPr'))
        rpr.set('sz', '2800'); rpr.set('b', '1')
        sf = etree.SubElement(rpr, qn('a:solidFill'))
        c = etree.SubElement(sf, qn('a:srgbClr')); c.set('val', 'FFFFFF')
        lat = etree.SubElement(rpr, qn('a:latin')); lat.set('typeface', 'Segoe UI')
    else:
        # remove date/footer/slide-number placeholders of layout
        pass

# Layout 6 = Blank: plain white (cover/sections drawn per slide)
# theme fonts -> Segoe UI via master title style
# drop temp slide
sldIdLst = prs.slides._sldIdLst
rId = sldIdLst[0].rId
prs.part.drop_rel(rId); sldIdLst.remove(sldIdLst[0])
prs.save(sys.argv[1])
print("ok", [l.name for l in prs.slide_layouts])
