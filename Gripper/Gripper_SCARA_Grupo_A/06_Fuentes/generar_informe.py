"""Produce el informe PDF y su lámina técnica a partir de la revisión R01."""
from collections import defaultdict
import csv
import json
from math import atan, cos, hypot, pi, radians, tan
from pathlib import Path
import sys
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
P = json.loads((HERE / "parametros.json").read_text(encoding="utf-8-sig"))
R = PACK / "03_Renders"
FESTO = "https://www.festo.com/media/pim/753/D15000100121753.pdf"
W, H = A4
LEFT, RIGHT = 47, W-47
WIDTH = RIGHT-LEFT
INK = colors.HexColor("#102B39")
TEXT = colors.HexColor("#304854")
MUTED = colors.HexColor("#5A6E79")
TEAL = colors.HexColor("#076B60")
DARK = colors.HexColor("#102B39")
LINE = colors.HexColor("#CFDCE0")
PALE = colors.HexColor("#EDF4F4")
MINT = colors.HexColor("#DDF1EC")
AMBER = colors.HexColor("#FFF0CB")
GOLD = colors.HexColor("#8B550E")
WHITE = colors.white
FONT_DIR = Path(r"C:\Windows\Fonts")

for name, filename in (("Report", "segoeui.ttf"), ("Report-Bold", "segoeuib.ttf"),
                       ("Report-Mono", "consola.ttf")):
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / filename)))
pdfmetrics.registerFontFamily("Report", normal="Report", bold="Report-Bold",
                              italic="Report", boldItalic="Report-Bold")

with (PACK / "04_Calculos/BOM_gripper_R01.csv").open(encoding="utf-8-sig", newline="") as bom_file:
    BOM = list(csv.DictReader(bom_file, delimiter=";"))
MASS = sum(float(it["Masa kg"].replace(",", ".")) for it in BOM if it["ID"] != "R01")
GROUPED_MASS = defaultdict(float)
for item in BOM:
    GROUPED_MASS[item["ID"].split("_")[0]] += float(item["Masa kg"].replace(",", "."))

def num(value, n=2):
    return f"{value:,.{n}f}".replace(",", "|").replace(".", ",").replace("|", ".")

m, s, a, z, p, c1 = (P[key] for key in ("mechanism","spring","motion","sizing","piece","cylinder"))
r = p["diameter_mm"]/2000
h = 1000*p["mass_kg"]/(p["density_kg_m3"]*pi*r**2)
band = h/3
beta = radians(m["cone_deg"])
stroke = m["usable_stroke_mm"]
dr = stroke*tan(beta)
acc_h = (a["r1_m"]*hypot(radians(a["alpha_deg_s2"]), radians(a["w1_deg_s"])**2)
         + a["r2_m"]*hypot(radians(a["alpha_deg_s2"]), radians(a["w2_deg_s"])**2))
f_h = p["mass_kg"]*acc_h
f_v = p["mass_kg"]*(a["g_m_s2"]+a["az_m_s2"])
f_r = hypot(f_h,f_v)
moment = f_h*band/1000
torque = p["mass_kg"]*r**2/2*radians(a["alpha4_deg_s2"])
q = f_r + moment/(r/2) + torque/r
n_req = z["load_factor"]*q/z["friction_insert"]
coef = tan(beta+atan(z["friction_cone"]))
spring_req = n_req*coef/z["guide_efficiency"]
n_avail = z["guide_efficiency"]*s["preload_n"]/coef
u_limit = z["load_factor"]*q/n_avail
k = s["shear_mpa"]*s["wire_mm"]**4/(8*s["mean_diameter_mm"]**3*s["active_turns"])
closed_length = s["free_length_mm"]-s["preload_n"]/k
open_length = closed_length-stroke
block = s["wire_mm"]*s["total_turns"]
f_max = s["preload_n"]+k*stroke
spring_index=s["mean_diameter_mm"]/s["wire_mm"]
kw=(4*spring_index-1)/(4*spring_index-4)+0.615/spring_index
tau_min = kw*8*s["preload_n"]*s["mean_diameter_mm"]/(pi*s["wire_mm"]**3)
tau_max = kw*8*f_max*s["mean_diameter_mm"]/(pi*s["wire_mm"]**3)
area=pi*(c1["piston_mm"]**2-c1["rod_mm"]**2)/4
p_min=(f_max+c1["return_n"]+c1["opening_losses_n"])/(0.1*area)
# La envolvente se informa desde la malla común al CAD y los renders.
mesh_data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
points = [v for code, item in mesh_data["items"].items() if code != "R01" for v in item["closed"]["v"]]
lo = [min(v[j] for v in points) for j in range(3)]
hi = [max(v[j] for v in points) for j in range(3)]
dims = [a-b for a,b in zip(hi,lo)]

out = PACK / "01_Informe/Informe_de_estado_Gripper_SCARA_R01.pdf"
pdf = Canvas(str(out), pagesize=A4, pageCompression=1)
pdf.setTitle("Gripper del robot SCARA · Informe de estado R01")
pdf.setSubject("Guía 7 · Grupo A · Diseño conceptual y predimensionamiento")
page_number = 0

def text(x,y,words,size=11,color=INK,font="Report",align="left"):
    pdf.setFont(font,size)
    pdf.setFillColor(color)
    operation = {"left":pdf.drawString,"right":pdf.drawRightString,"center":pdf.drawCentredString}[align]
    operation(x,y,words)

def rect(x,y,w,h,color,radius=0):
    pdf.setFillColor(color)
    if radius:
        pdf.roundRect(x,y,w,h,radius,fill=1,stroke=0)
    else:
        pdf.rect(x,y,w,h,fill=1,stroke=0)

def line(x,y,x2,y2,color=LINE,width=0.65):
    pdf.setStrokeColor(color)
    pdf.setLineWidth(width)
    pdf.line(x,y,x2,y2)

def paragraph(content,x,top,w,size=11,leading=16,color=TEXT,bold=False):
    style=ParagraphStyle("p",fontName="Report-Bold" if bold else "Report",fontSize=size,
                         leading=leading,textColor=color,spaceBefore=0,spaceAfter=0)
    element=Paragraph(content,style)
    _,height=element.wrap(w,1000)
    element.drawOn(pdf,x,top-height)
    return top-height

def block_title(x,y,label):
    text(x,y,label,13,TEAL,"Report-Bold")

def table(x,top,widths,headers,rows,row_h=32):
    y=top
    rect(x,y-24,sum(widths),24,DARK,3)
    dx=x
    for w,key in zip(widths,headers):
        text(dx+9,y-16,key,9.3,WHITE,"Report-Bold")
        dx+=w
    y-=24
    for i,row in enumerate(rows):
        rect(x,y-row_h,sum(widths),row_h,WHITE if i%2 else PALE)
        for j,(w,value) in enumerate(zip(widths,row)):
            origin=x+sum(widths[:j])
            paragraph(str(value),origin+9,y-5,w-17,9.3,11.8,bold=j==0)
        line(x,y-row_h,x+sum(widths),y-row_h)
        y-=row_h
    return y

def picture(name,x,y,w,h,trim=False):
    with Image.open(R / (name+".png")) as source:
        source.load()
        if trim and source.mode=="RGBA":
            bounds=source.getchannel("A").getbbox()
            if bounds:
                source=source.crop(bounds)
        sw,sh=source.size
        scale=min(w/sw,h/sh)
        iw,ih=sw*scale,sh*scale
        pdf.drawImage(ImageReader(source),x+(w-iw)/2,y+(h-ih)/2,iw,ih,mask="auto")
    return x+(w-iw)/2,y+(h-ih)/2,iw,ih

def start(title=None, subtitle=None):
    global page_number
    page_number+=1
    text(LEFT,799,"PROYECTO INTEGRADOR / UNER",9,TEAL,"Report-Bold")
    text(RIGHT,799,"GRUPO A  ·  GUÍA 7  ·  R01",9,MUTED,"Report-Bold","right")
    line(LEFT,786,RIGHT,786)
    if title:
        text(LEFT,744,title,29,INK,"Report-Bold")
    if subtitle:
        paragraph(subtitle,LEFT,724,WIDTH,10.7,15)
    line(LEFT,51,RIGHT,51)
    text(LEFT,34,"GRIPPER SCARA  /  30.11.2026  /  DISEÑO CONCEPTUAL",8.2,MUTED,"Report-Bold")
    text(RIGHT,34,f"{page_number:02d} / 07",8.6,MUTED,"Report-Bold","right")

def end():
    pdf.showPage()

def caption(x,y,label):
    text(x,y,label,8.8,MUTED,"Report")

def callout(x,y,w,h,title,body,fill=MINT):
    rect(x,y,w,h,fill,6)
    text(x+12,y+h-18,title,10.8,GOLD if fill==AMBER else TEAL,"Report-Bold")
    paragraph(body,x+12,y+h-27,w-24,9.8,14,TEXT)

def metric(x,y,w,value,label):
    rect(x,y,w,68,PALE,6)
    text(x+11,y+34,value,22,INK,"Report-Bold")
    paragraph(label,x+12,y+26,w-23,8.7,10.2,MUTED)

def arrow(x,y,x2,y2,color=TEAL):
    import math
    line(x,y,x2,y2,color,0.8)
    for x0,y0,dx,dy in ((x2,y2,x2-x,y2-y),(x,y,x-x2,y-y2)):
        aa=math.atan2(dy,dx)
        for off in (-0.52,0.52):
            line(x0,y0,x0-5.5*cos(aa+off),y0-5.5*math.sin(aa+off),color,0.8)

# 1 / Portada
start()
text(LEFT,740,"Gripper del robot",38,INK,"Report-Bold")
text(LEFT,693,"SCARA",53,INK,"Report-Bold")
text(LEFT,655,"Informe de estado y diseño conceptual R01",13,TEAL,"Report-Bold")
rect(LEFT,201,WIDTH,420,PALE,8)
picture("01_Ensamble_cerrado",RIGHT-297,213,282,395)
text(LEFT+18,583,"Efector final de tres mordazas",13,INK,"Report-Bold")
paragraph("Pinza radial autocentrante para la pieza cilíndrica del Grupo A. El resorte cierra el agarre y un actuador neumático de tracción abre las mordazas.",LEFT+18,566,193,11.2,16)
line(LEFT+18,489,LEFT+198,489)
block_title(LEFT+18,466,"Entrega R01")
paragraph("CAD en dos posiciones, cuatro vistas de presentación, dos ortogonales, memoria de cálculo, BOM y antecedentes de la Guía 7.",LEFT+18,449,185,11,16)
callout(LEFT+16,236,195,109,"Integración pendiente",
        f"El gripper modelado pesa {num(MASS)} kg sin carga. El presupuesto anterior para el conjunto Z + gripper era {num(z['robot_z_and_gripper_budget_kg'],0)} kg.",AMBER)
metric(LEFT,107,158,"3 kg","Carga de referencia")
metric(LEFT+171,107,158,"Ø87,5 mm","Diámetro de la pieza")
metric(LEFT+342,107,WIDTH-342,f"{num(p_min)} bar(g)","Presión mínima estimada")
caption(LEFT,79,"Ensamble cerrado con la pieza de referencia  ·  render del modelo R01")
end()

# 2 / Funcionamiento
start("Arquitectura del gripper","Sección axial generada a partir del CAD cerrado. El actuador está representado por su envolvente exterior.")
rect(LEFT,163,302,516,PALE,7)
picture("03_Corte_A-A",LEFT+9,176,284,474,True)
caption(LEFT+10,657,"CORTE A-A / AGARRE CERRADO")
x=365
content = [
    ("01","Cierre por resorte","El resorte empuja hacia abajo el asiento móvil. El vástago baja el portaconos y el cono exterior empuja las tres mordazas hacia el eje."),
    ("02","Apertura neumática","El AEVUZ tira del vástago. El cono interior desplaza los seguidores hacia afuera mientras el cono exterior deja paso."),
    ("03","Guiado radial","Tres canales a 120° guían las mordazas. La carga lateral se deriva hacia los apoyos del bastidor."),
    ("04","Carrera y ajuste","El tope fijo limita el alzado útil a 6 mm. El asiento inferior representa el apoyo ajustable de precarga."),
]
for j,(n,title,desc) in enumerate(content):
    y=657-j*103
    rect(x,y-18,26,20,MINT,3)
    text(x+13,y-12,n,8.4,TEAL,"Report-Bold","center")
    text(x+34,y-13,title,11,INK,"Report-Bold")
    paragraph(desc,x,y-27,RIGHT-x,9.8,14)
callout(LEFT,69,WIDTH,73,"Secuencia considerada",
        "Apoyar la pieza antes de dar aire para la apertura. Para tomarla, abrir, posicionar, descargar el aire y cerrar por resorte. La retención ante fallas de circuito requiere análisis específico.")
end()

# 3 / Lámina
start("Lámina de conjunto","Cotas nominales en milímetros. Origen Z0 en la cara superior teórica de la carga. Vistas ortográficas del R01.")
block_title(LEFT,681,"Alzado cerrado")
block_title(330,681,"Planta inferior abierta")
pic_x,pic_y,pic_w,pic_h=picture("05_Alzado",LEFT+2,282,254,377)
scale=pic_h/351
axis=pic_x+pic_w/2
z0=pic_y+pic_h/2-99*scale
z_top=z0+hi[2]*scale
z_jaw=z0+lo[2]*scale
xa,xb=axis+lo[0]*scale,axis+hi[0]*scale
line(axis,pic_y-5,axis,pic_y+pic_h+4,LINE,0.55)
line(xa,z_top,301,z_top,LINE)
line(xb,z_jaw,301,z_jaw,LINE)
arrow(298,z_jaw,298,z_top)
pdf.saveState()
pdf.translate(292,(z_top+z_jaw)/2)
pdf.rotate(90)
text(0,0,num(dims[2])+" total sin pieza",9,TEAL,"Report-Bold","center")
pdf.restoreState()
dim_y=273
line(xa,310,xa,dim_y-5,LINE)
line(xb,310,xb,dim_y-5,LINE)
arrow(xa,dim_y,xb,dim_y)
text((xa+xb)/2,dim_y-14,num(dims[0],1)+" en X",8.8,TEAL,"Report-Bold","center")
rect(325,405,RIGHT-325,229,PALE,6)
picture("06_Planta_inferior_abierta",332,413,RIGHT-338,212,True)
caption(330,382,"Mordazas a 0°, 120° y 240°.")
caption(330,367,"Insertos con arco de contacto de 90°.")
caption(330,352,"Carga retirada para mostrar la apertura.")
caption(330,319,"Envolvente Y nominal de "+num(dims[1],1)+" mm.")
caption(330,304,"Interfaz Z de 4 × Ø6,8 en círculo Ø42.")
caption(330,289,"Patrón de interfaz propuesto para el R01.")
table(LEFT,234,[158,95,WIDTH-253],["COTA","VALOR","REFERENCIA"],[
    ["Pieza cilíndrica",f"Ø87,50 × {num(h)}","Guía 7 y volumen calculado."],
    ["Banda de contacto",num(band),"Tercio superior de la pieza."],
    ["Semiángulo / carrera útil","7,5° / 6,00","Cono exterior e interior, tope axial."],
    ["Apertura radial ideal",num(dr,3),f"Incremento diametral equivalente de {num(2*dr,3)} mm."],
],29)
end()

# 4 / A
start("Carga y agarre","Apartado A de la Guía 7. Predimensionamiento derivado de la envolvente dinámica y la geometría de la carga.")
callout(LEFT,611,WIDTH,73,"Datos de partida",
        "Carga de 3 kg, Ø87,5 mm y 7,83 g/cm³. R₁ = 0,475 m, R₂ = 0,275 m, velocidades de 290 y 315°/s y desaceleración adoptada de 2.850°/s².")
block_title(LEFT,583,"Envolvente y demanda")
y=table(LEFT,569,[182,94,WIDTH-276],["MAGNITUD","VALOR","CRITERIO"],[
    ["Aceleración horizontal",num(acc_h)+" m/s²","Suma de envolventes tangencial y centrípeta de cada eslabón."],
    ["Fuerzas horizontal y vertical",f"{num(f_h)} / {num(f_v)} N","Masa por aceleración horizontal, y masa por gravedad más aceleración vertical."],
    ["Momento de vuelco",num(moment,3)+" N·m","Fuerza horizontal por excentricidad de la banda."],
    ["Par sobre A4",num(torque,3)+" N·m","Inercia cilíndrica y desaceleración de A4 adoptada."],
    ["Demanda agregada de contacto",num(q)+" N","Resultante + momento/radio efectivo + par/radio."],
    ["Normal total requerida",num(n_req)+" N","Factor 2 y rozamiento pieza–inserto de 0,30."],
],38)
block_title(LEFT,y-26,"Supuestos que influyen en el resultado")
paragraph("Se interpretan las velocidades angulares como absolutas. El movimiento vertical se estima en 1 m/s² y A4 toma la desaceleración de emergencia supuesta. Se usa un radio efectivo de vuelco de D/4. Queda pendiente resolver el reparto entre insertos y cargas combinadas con la geometría definitiva.",LEFT,y-38,WIDTH,10.4,15.8)
callout(LEFT,81,WIDTH,75,"Flexión preliminar de la mordaza",
        "La sección de 25 × 10 mm con 35 mm de vuelo da 126 MPa nominales bajo 1.500 N radiales. Quedan por calcular el seguidor, los contactos locales, las uniones, la rigidez y la concentración de tensiones.")
end()

# 5 / B y C
start("Resorte y presión","Apartados B y C de la Guía 7. Resorte de compresión y apertura por tracción, con la pieza apoyada.")
block_title(LEFT,685,"B  /  Resorte helicoidal de bloqueo")
y=table(LEFT,671,[177,145,WIDTH-322],["MAGNITUD","VALOR","BASE"],[
    ["Alambre / diámetro medio","Ø6 / Ø36 mm","Ø42 exterior y Ø30 interior."],
    ["Espiras / longitud libre","12 activas + 2 / 140 mm","Extremos cerrados y rectificados previstos."],
    ["Rigidez / precarga",f"{num(k)} N/mm / 820 N","Módulo de corte de 80.000 MPa."],
    ["Longitud cerrada / abierta",f"{num(closed_length)} / {num(open_length)} mm","Reserva nominal de "+num(open_length-block)+" mm frente a bloque."],
    ["Fuerza axial requerida / máxima",f"{num(spring_req)} / {num(f_max)} N","Necesidad al cierre y fuerza al abrir."],
    ["Normal disponible / μ mínimo",f"{num(n_avail)} N / {num(u_limit,3)}","μ del cono de 0,10 y guía de 0,90."],
    ["Cortante mínimo / máximo",f"{num(tau_min)} / {num(tau_max)} MPa",f"Media {num((tau_min+tau_max)/2,1)} y alternante {num((tau_max-tau_min)/2,1)} MPa."],
],32)
paragraph("El CAD usa una hélice equivalente. Extremos, tolerancias, guiado, relajación y vida a fatiga dependen del resorte suministrado.",LEFT,y-11,WIDTH,9.8,14)
block_title(LEFT,354,"C  /  Actuador de tracción y presión")
y=table(LEFT,340,[167,130,WIDTH-297],["MAGNITUD","VALOR","BASE"],[
    ["Actuador Festo","AEVUZ-50-25-A-P-A","Código 157285. Vástago Ø16, carrera nominal 25 mm."],
    ["Área anular",num(area)+" mm²","Pistón Ø50 mm menos sección del vástago."],
    ["Retorno y pérdidas","120 N + 70 N","Presupuestos de cálculo para este mecanismo."],
    ["Mínima / cámara propuesta",f"{num(p_min)} / 7,50 bar(g)",f"Margen nominal de {num(c1['supply_bar']-p_min)} bar."],
],34)
paragraph("El catálogo lista 999 N teóricos a 6 bar para AEVUZ de diámetro 50. La presión anterior se deriva por área anular con presupuestos explícitos de retorno y pérdidas. La fuerza de tracción durante el tramo útil depende de la carrera y del retorno interno.",LEFT,y-12,WIDTH,9.9,14)
text(LEFT,99,"Referencia del fabricante  /  Festo ADVU/AEVU, pp. 33–37 y 41",9,TEAL,"Report-Bold")
pdf.linkURL(FESTO,(LEFT,96,RIGHT,112),relative=0)
end()

# 6 / Estado
start("Estado e integración","Qué resuelve la revisión R01 y qué datos hacen falta para cerrar el diseño del efector final.")
callout(LEFT,595,WIDTH,85,"La masa excede el presupuesto anterior",
        f"El gripper R01 suma {num(MASS)} kg sin la carga. Con la pieza de 3 kg, el conjunto movilizado asciende a {num(MASS+p['mass_kg'])} kg antes de sumar el eje Z. El gripper solo excede en {num(MASS-z['robot_z_and_gripper_budget_kg'])} kg el presupuesto previo de 2 kg para gripper y Z.",AMBER)
block_title(LEFT,570,"Componentes con mayor incidencia en masa")
weights=[
    ("Tres mordazas y seguidores",GROUPED_MASS["B03"]),
    ("Par de conos",GROUPED_MASS["C01"]+GROUPED_MASS["C02"]),
    ("Actuador (estimación de catálogo)",GROUPED_MASS["D01"]),
    ("Brida Z",GROUPED_MASS["A05"]),
    ("Resto de los componentes",MASS-GROUPED_MASS["B03"]-GROUPED_MASS["C01"]-GROUPED_MASS["C02"]-GROUPED_MASS["D01"]-GROUPED_MASS["A05"]),
]
for idx,(label,value) in enumerate(weights):
    y=546-22*idx
    text(LEFT,y,label,9.8,TEXT)
    rect(LEFT+207,y-2,185,9,PALE,3)
    rect(LEFT+207,y-2,185*value/1.65,9,TEAL if idx<2 else colors.HexColor("#709A9D"),3)
    text(RIGHT,y,num(value)+" kg",9.6,INK,"Report-Bold","right")
caption(LEFT,431,"Estimación por volumen y densidad nominal. Actuador estimado con datos de familia Festo.")
block_title(LEFT,401,"Estado por disciplina")
table(LEFT,388,[112,165,WIDTH-277],["DISCIPLINA","DISPONIBLE EN R01","PENDIENTE"],[
    ["Geometría y CAD","Bastidor, tres guías, dos conos, resorte y dos posiciones.","Cerrar fijaciones, holguras, tolerancias y superficies de contacto."],
    ["Estructura","Flexión nominal y masa por componente.","Reparto de carga, resistencia combinada, rigidez y vida de guías y uniones."],
    ["Resorte","Precarga, recorrido, tensiones y reserva a bloque.","Definir resorte suministrado, extremos, pandeo, desgaste y fatiga."],
    ["Neumática","Actuador de referencia y presión calculada.","Confirmar fuerza en carrera, pérdidas, válvula de descarga y condición de falla."],
    ["Integración con Z","Interfaz superior y envolvente de referencia.","Alinear patrón al CAD del SCARA, aligerar o actualizar masa, inercia y dinámica."],
],45)
paragraph("Estado de la evidencia. Predimensionamiento analítico y CAD conceptual entregados. Ensayos, simulaciones de resistencia, evaluación de interferencias y cierre para fabricación pendientes.",LEFT,126,WIDTH,9.8,14,TEAL,bold=True)
end()

# 7 / Despiece
start("Despiece y archivos","La nomenclatura del CAD, la escena de Blender y la BOM comparten los mismos identificadores.")
rect(LEFT,252,WIDTH,437,PALE,7)
picture("04_Despiece",LEFT+17,260,WIDTH-34,421,True)
block_title(LEFT,229,"Conjuntos del modelo")
paragraph("<b>A</b> Bastidor e interfaz Z  ·  <b>B</b> Mordazas y guías  ·  <b>C</b> Conos, resorte y tracción<br/><b>D</b> Envolvente del cilindro  ·  <b>R</b> Pieza de referencia y condición de agarre",LEFT,216,WIDTH,10,15)
line(LEFT,175,RIGHT,175)
block_title(LEFT,157,"Fuentes")
paragraph("Enunciado Guía 7 de UNER y memoria preliminar del Grupo A. Excel dinámico y memoria de Parte 2 incluidos en 05_Antecedentes. Catálogo Festo Compact cylinder ADVU/AEVU, edición 2024/04. Datos de resorte y rozamiento adoptados en la memoria original.",LEFT,144,WIDTH,9.5,13.5)
text(LEFT,84,"Catálogo de Festo  /  PDF del fabricante",9,TEAL,"Report-Bold")
pdf.linkURL(FESTO,(LEFT,80,RIGHT,95),relative=0)
end()
pdf.save()
print(f"Informe generado: {out.name}")

