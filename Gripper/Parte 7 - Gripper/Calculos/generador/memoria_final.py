"""Memoria PDF verificable del diseno final, incisos A B C."""
from pathlib import Path
import json,math
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,Flowable
from reportlab.lib.utils import ImageReader
G=Path(__file__).resolve().parent
B=G.parents[1]
R=json.loads((B/'Calculos'/'Resultados_Finales_CAD_GrupoA.json').read_text(encoding='utf-8'))
M=json.loads((B/'Modelo 3D'/'Lista_Piezas_y_Masas.json').read_text(encoding='utf-8'))
V=json.loads((B/'Modelo 3D'/'verificacion_movimiento.json').read_text(encoding='utf-8'))
C=B/'Modelo 3D'/'Capturas'
OUT=B/'Memoria de Calculo';OUT.mkdir(exist_ok=True)
FIG=B/'Figuras';FIG.mkdir(exist_ok=True)
pdfmetrics.registerFont(TTFont('Arial',r'C:\Windows\Fonts\arial.ttf'))
pdfmetrics.registerFont(TTFont('ArialB',r'C:\Windows\Fonts\arialbd.ttf'))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='ArialB',italic='Arial',boldItalic='ArialB')
body=ParagraphStyle('body',fontName='Arial',fontSize=10.3,leading=14,spaceAfter=8)
title=ParagraphStyle('title',parent=body,fontName='ArialB',fontSize=24,leading=29,spaceAfter=15)
head=ParagraphStyle('head',parent=body,fontName='ArialB',fontSize=15,leading=19,spaceAfter=12)
sub=ParagraphStyle('sub',parent=body,fontName='ArialB',fontSize=11,leading=15,spaceBefore=8,spaceAfter=6)
small=ParagraphStyle('small',parent=body,fontSize=8.5,leading=11,spaceAfter=5)
cellstyle=ParagraphStyle('cell',parent=body,fontSize=9.3,leading=12,spaceAfter=0)
caption=ParagraphStyle('caption',parent=small,alignment=TA_CENTER)
blue=colors.HexColor('#203F5C');gray=colors.HexColor('#D9D9D9')
W,H=595.276,841.89
CW=W-100
story=[]
def f(v,n=2): return f'{v:.{n}f}'.replace('.',',')
def p(t,style=body):story.append(Paragraph(t,style))
def section(t):p(t,head)
def tab(headers,rows,widths=None):
    data=[[Paragraph(str(x),cellstyle) for x in headers]]+[[Paragraph(str(x),cellstyle) for x in row] for row in rows]
    t=Table(data,colWidths=widths or [CW/len(headers)]*len(headers),repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E5EBF1')),('GRID',(0,0),(-1,-1),.4,gray),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7)]))
    story.append(t);story.append(Spacer(1,10))
def picture(name,height):
    im=Image(str(C/name));im.drawWidth=im.imageWidth/im.imageHeight*height;im.drawHeight=height;story.append(im)
def newpage():story.append(PageBreak())
class ForceDiagram(Flowable):
    def __init__(self,kind='carga'): Flowable.__init__(self);self.width=CW;self.height=172;self.kind=kind
    def draw(self):
        c=self.canv;c.setFont('Arial',9);c.setStrokeColor(blue);c.setFillColor(blue)
        def arrow(x,y,dx,dy,text,tx=0,ty=0):
            c.setLineWidth(1.4);c.line(x,y,x+dx,y+dy)
            a=math.atan2(dy,dx)
            for sign in [-1,1]:c.line(x+dx,y+dy,x+dx-7*math.cos(a+sign*.35),y+dy-7*math.sin(a+sign*.35))
            c.drawString(x+dx+tx,y+dy+ty,text)
        if self.kind=='carga':
            c.setFillColor(colors.HexColor('#EDF1F5'));c.rect(180,28,135,116,fill=1,stroke=1);c.setFillColor(blue)
            c.line(180,106,315,106);c.drawString(190,131,'Contacto en h/3')
            arrow(140,118,38,0,'N',-15,8);arrow(355,118,-38,0,'N',5,8)
            arrow(185,109,0,43,'Tz',-20,4);arrow(310,109,0,43,'Tz',4,4)
            c.circle(247,78,3,fill=1);c.drawString(255,78,'CG')
            arrow(247,73,0,-55,'Fz = 59,43 N',10,-1)
            arrow(242,78,-90,0,'Fx',-16,8)
            c.circle(286,59,6);c.line(282,55,290,63);c.line(282,63,290,55);c.drawString(300,56,'Fy fuera del plano')
            c.drawString(30,8,'Proyección XZ. Fh = 127,68 N; su dirección horizontal puede variar.')
        else:
            c.setFillColor(colors.HexColor('#EDF1F5'));c.rect(209,54,78,65,fill=1,stroke=1);c.setFillColor(blue)
            c.drawString(222,82,'Vástago')
            arrow(248,121,0,40,'p A η',10,0)
            arrow(225,51,0,-38,'F2',-20,-8);arrow(270,51,0,-38,'Fret',6,-8)
            c.drawString(47,90,'Apertura hacia arriba')
            c.drawString(330,90,'p A η ≥ F2 + Fret')
class SpringPlot(Flowable):
    def __init__(self):Flowable.__init__(self);self.width=CW;self.height=177
    def draw(self):
        c=self.canv;c.setFont('Arial',9);c.setStrokeColor(blue);c.setFillColor(blue)
        x0,y0=55,28;sx,sy=8,.115
        c.line(x0,y0,x0+365,y0);c.line(x0,y0,x0,y0+128)
        c.drawString(x0+300,8,'Flecha δ [mm]');c.drawString(5,151,'F [N]')
        ds=R['longitud_libre_mm']-R['longitud_bloque_mm']
        c.setLineWidth(1.5);c.line(x0,y0,x0+ds*sx,y0+R['fuerza_bloque_N']*sy)
        for label,F,L in [('Cerrado',R['precarga_resorte_N'],R['longitud_cerrado_mm']),('Abierto',R['fuerza_resorte_abierto_N'],R['longitud_abierto_mm'])]:
            de=130-L;x=x0+de*sx;y=y0+F*sy
            c.circle(x,y,3,fill=1);c.setDash(2,3);c.line(x,y,x,y0);c.setDash()
            c.drawString(x-12,y+10,label+' '+f(F,0)+' N')
        c.drawString(x0+ds*sx-16,y0+R['fuerza_bloque_N']*sy+10,'Bloque')

p('Diseño del gripper del robot SCARA',title)
p('Memoria de cálculo de la Guía N° 7',head)
p('Mecanismos y Elementos de Máquinas 2026 · Grupo A')
p('Se diseña una pinza normalmente cerrada para una carga cilíndrica de 3 kg y Ø87,5 mm. El resorte aplica el cierre y el cilindro FESTO AEVUZ abre las mordazas. La verificación cubre agarre, vuelco, flexión nominal, resorte y presión de desbloqueo bajo las hipótesis indicadas.')
picture('Gripper_Cerrado_Isometrica.png',363)
p('Figura 1. Conjunto modelado en Inventor 2027 con la carga del Grupo A.',caption)
tab(['Dato obligatorio','Valor'],[['Carga máxima','3 kg'],['Diámetro y densidad','87,5 mm · 7,83 g/cm³'],['Altura calculada',f(R['altura_carga_mm'])+' mm']],[CW*.58,CW*.42])
p('Los resultados finales usan L0 = 130 mm y el brazo real de las mordazas. Sustituyen los valores preliminares del traspaso.',small)
newpage()

section('1 Inciso A Condición de carga y fuerza de agarre')
p('La Parte 2 adopta ángulos absolutos para los dos eslabones. Se usan L1 = 475 mm, L2 = 275 mm, ω1 = 290 °/s, ω2 = 315 °/s y frenado αf = 3 · 950 °/s². Con ambos eslabones alineados, las aceleraciones normales y tangenciales se suman. La aceleración vertical az = 10 m/s² es una hipótesis que debe confirmar la cátedra.')
tab(['Magnitud','Expresión','Resultado'],[
 ['Altura','h = 4 m / (ρ π D²)',f(R['altura_carga_mm'])+' mm'],
 ['Zona de agarre','hg = h/3',f(R['altura_contacto_mm'])+' mm'],
 ['Aceleración normal','an = ω1² L1 + ω2² L2',f(R['aceleracion_normal_m_s2'])+' m/s²'],
 ['Aceleración tangencial','at = αf (L1 + L2)',f(R['aceleracion_tangencial_m_s2'])+' m/s²'],
 ['Horizontal','ah = √(an² + at²)',f(R['aceleracion_horizontal_m_s2'])+' m/s²'],
 ['Resultante','a = √(ah² + (g+az)²)',f(R['aceleracion_resultante_m_s2'])+' m/s²'],
 ['Fuerza a retener','F = m a',f(R['fuerza_resultante_N'])+' N'],
 ['Normal mínima por mordaza','Nmin = S F / (2 μ)',f(R['normal_minima_por_mordaza_N'])+' N'],
 ['Normal instalada','N = F1 / [2 tan(β+atan μc)]',f(R['normal_instalada_por_mordaza_N'])+' N'],
 ['Seguridad al deslizamiento','2 μ N / F',f(R['seguridad_deslizamiento'],3)]
],[145,220,CW-365])
p('Se adopta S = 2, μ = 0,15 para las caras de agarre secas y μc = 0,10 para los conos lubricados. El resorte interno del cilindro ayuda al cierre; no se utiliza esa contribución para acreditar el agarre.')
story.append(ForceDiagram())
p('Figura 2. Diagrama de cuerpo libre de la carga y sus componentes.',caption)
newpage()

section('2 Geometría y transmisión del movimiento')
p('Cada mordaza tiene una cara cóncava R = 43,75 mm y toma el tercio superior de la carga. Las guías impiden la rotación y el levantamiento de los carros. Las lengüetas quedan entre los dos conos, unidos al tirante. Al subir el vástago, el cono interior abre la pinza; el resorte vuelve a cerrar al quitar el aire.')
images=[]
for file in ['Gripper_Cerrado_Corte_A_A.png','Gripper_Abierto_Corte_A_A.png']:
    im=Image(str(C/file),width=220,height=264);images.append(im)
story.append(Table([images],colWidths=[CW/2,CW/2]))
p('Figura 3. Corte A-A en posición cerrada y abierta. El alojamiento incluye el resorte guiado.',caption)
tab(['Cota','Valor final','Función'],[
 ['Ángulo de cuña β','12°','No está acotado en la guía'],
 ['Carrera útil','12 mm','Limitada por tope axial'],
 ['Apertura radial','2,551 mm por mordaza','Δr = s tan β'],
 ['Sección nominal del dedo','60 × 12 mm','Radio R2 en el codo'],
 ['Brazo conservador de flexión','144,912 mm','Alojamiento real del resorte'],
 ['Interfaz con eje Z','Brida Ø50 × 10 mm','Captura entre cazoleta y tapa'],
 ['Guía del resorte','Ø32 exterior · Ø27 interior','Montada fija en el asiento']
],[153,155,CW-308])
p('La cara interior de la lengüeta es tangente al cono; este alivio evita la interferencia que produce trasladar radialmente un sector de cono. El acople dispone de paso Ø26,5 mm a través de la placa del cilindro. El patrón de fijación de la brida se orienta sobre los ejes para despejar la tornillería del AEVUZ.',small)
newpage()

section('3 Inciso A Vuelco y resistencia de la mordaza')
p('El centro de gravedad queda e = h/3 = 21,239 mm por debajo del centro de agarre. El momento horizontal de vuelco es 2,712 N·m. Para verificar simultáneamente fuerza y momento se consideran las normales de las caras cóncavas, además del rozamiento vertical. La comprobación siguiente es un equilibrio estático suficiente con presión no negativa; no representa un análisis elástico de contacto.')
p('Se toman cuatro regiones de contacto finitas en cada mordaza: ángulos |θ| entre 20° y 43,292°, y coordenadas verticales |z| entre 6 y 10,619 mm respecto del centro de agarre. Dentro de cada región se considera presión constante. Los pesos relativos se escriben 1 + a sθ + b sθ sz ± c sz, donde sθ y sz valen ±1 y el signo de c cambia entre mordazas.')
p('Las integrales dan Q = tan((θm+θ0)/2), z̄ = 8,310 mm, ȳ = 22,482 mm y x̄ = 37,185 mm. Se aplica el factor S = 2 a las fuerzas y a los momentos. Para cualquier orientación horizontal, es suficiente que H = √(U²+V²) &lt; 1 y q ≤ μ, con:')
tab(['Símbolo','Definición','Resultado'],[
 ['q','S Fz / (2 N)',f(R['cociente_corte_normal_para_S2'],4)],
 ['U','S Fh / (2 N Q) · [1 + (e + ȳ q/Q)/z̄]',f(R['contacto_U_S2'],4)],
 ['V','S Fh / (2 N z̄) · (e + x̄ q)',f(R['contacto_V_S2'],4)],
 ['H','√(U² + V²)',f(R['contacto_condicion_presion_positiva_S2'],4)+' &lt; 1'],
 ['Presión máxima','Cota de las ocho regiones',f(R['contacto_presion_maxima_cota_MPa'])+' MPa']
],[60,335,CW-395])
p('La condición H &lt; 1 permite presiones de compresión en todas las regiones. La tracción vertical por rozamiento se elige proporcional a p cos θ; su cociente con la presión normal es como máximo q = 0,0616, inferior a μ = 0,15. Así se obtiene un campo de reacciones que equilibra la fuerza y el vuelco con S = 2. Esta comprobación requiere mantener la geometría cóncava y los coeficientes adoptados.')
tab(['Flexión del dedo','Expresión','Resultado'],[
 ['Módulo resistente','W = b t²/6','1.440 mm³'],
 ['Tensión nominal','σ = N L / W',f(R['tension_nominal_mordaza_MPa'])+' MPa'],
 ['Seguridad nominal SAE 1045','310 / σ',f(R['seguridad_nominal_mordaza'])],
 ['Sensibilidad a concentración','310 / (2 σ)',f(R['seguridad_mordaza_Kt_2'])]
],[170,190,CW-360])
p('Se especifica SAE 1045 con fluencia adoptada de 310 MPa. El factor Kt = 2 es una hipótesis de sensibilidad para el codo R2, no un resultado de FEM. La verificación nominal y esa sensibilidad dan margen estático; quedan pendientes la validación local del codo y la revisión detallada de las fijaciones para fabricación.',small)
newpage()

section('4 Inciso B Resorte de bloqueo')
p('Se especifica alambre Si-Cr templado en aceite, extremos cerrados y amolados, y granallado según la hipótesis de fatiga de la planilla. La precarga se obtiene con la longitud libre de 130 mm y la longitud instalada de 104,093 mm. La guía fija evita el pandeo lateral.')
tab(['Magnitud','Expresión o especificación','Resultado'],[
 ['Alambre y diámetro medio','d · D','6,5 mm · 40 mm'],
 ['Espiras','Na activas · nt totales','11,5 · 13,5'],
 ['Rigidez','k = G d⁴ / (8 D³ Na)',f(R['rigidez_N_mm'],3)+' N/mm'],
 ['Longitud libre / cerrada / abierta','L0 · L1 · L2','130 · 104,093 · 92,093 mm'],
 ['Longitud a bloque','Ls = nt d','87,750 mm'],
 ['Precarga / máxima','F1 = k(L0−L1) · F2 = F1+12k',f(R['precarga_resorte_N'])+' · '+f(R['fuerza_resorte_abierto_N'])+' N'],
 ['Separación hasta bloque abierto','L2 − Ls',f(R['separacion_hasta_bloque_abierto_mm'],3)+' mm'],
 ['Margen de flecha de Clase 5','(L0−Ls)/(L0−L2)',f(R['margen_flecha_clase5'],3)+' ≥ 1,1']
],[150,220,CW-370])
story.append(SpringPlot())
p('Figura 4. Diagrama de fuerza y flecha del resorte con precarga.',caption)
tab(['Comprobación','Criterio','Resultado'],[
 ['Tensiones','Wahl: Kw = 1,2455','τ1 = 284,82 · τ2 = 416,74 MPa'],
 ['Estática','Ssy = 0,5 Sut = 819,01 MPa','n = '+f(R['seguridad_estatica_resorte'],3)],
 ['Fatiga Soderberg','1/n = τa/Se + τm/Ssy','n = '+f(R['seguridad_fatiga_Soderberg'],3)],
 ['Estabilidad','L0/D = 3,25 &gt; 2,63','Requiere la guía modelada']
],[140,210,CW-350])
p('Sut = 2005/d^0,108 = 1638,02 MPa. Se = 199,71 MPa conserva los factores de la Clase 5 de la planilla. El CAD usa una hélice nativa equivalente; no se presenta como una verificación del Generador de resortes de Design Accelerator. La masa del resorte se asigna desde la longitud teórica del alambre, 0,442 kg.',small)
newpage()

section('5 Inciso C Presión de desbloqueo')
p('El AEVUZ-50-25-A-P-A es de simple efecto en tracción y tiene 25 mm de carrera nominal. La carrera útil se limita a 12 mm. Se usa la fuerza publicada de 999 N a 6 bar para definir un área equivalente conservadora de 1.665 mm²; no se confunde con el diámetro real del vástago, que es Ø16 mm.')
tab(['Magnitud','Expresión','Resultado'],[
 ['Área equivalente','Aeq = 999 / 0,6','1.665 mm²'],
 ['Retorno interno','Cota superior de curva FESTO','60 N'],
 ['Rendimiento adoptado','η','0,95'],
 ['Fuerza requerida','(F2 + Fret) / η',f((R['fuerza_resorte_abierto_N']+60)/.95)+' N'],
 ['Presión mínima','pmin = 10 (F2+Fret)/(η Aeq)',f(R['presion_minima_bar'],3)+' bar'],
 ['Regulación de diseño','Con alimentación suficiente','7 bar'],
 ['Reacción estática del tope','η p Aeq − Fret − F2',f(R['reaccion_tope_a_7bar_N'])+' N'],
 ['Compresión media del tope','Ftope / [π(40²−26²)/4]',f(R['tension_tope_MPa'],3)+' MPa']
],[145,230,CW-375])
story.append(ForceDiagram('vastago'))
p('Figura 5. Equilibrio axial del conjunto móvil durante el desbloqueo.',caption)
p('La curva 2 de FESTO para AEVU/AEVUZ-50 figura en el catálogo ADVU_ENUS, página 37. Su fuerza de retorno está acotada por aproximadamente 60 N en la carrera completa. Se conserva esa cota superior en el cálculo. La fuerza adicional del retorno ayuda al cierre y se omite en la capacidad de agarre.')
p('Una red de 6 bar no satisface el mínimo calculado de 6,083 bar. La regulación adoptada requiere alimentación que permita mantener 7 bar en el actuador. El tope es obligatorio: con 25 mm completos se superaría la longitud a bloque del resorte. Su comprobación anterior es estática; el ajuste de velocidad debe limitar el impacto al abrir.')
newpage()

section('6 Verificación del modelo y masa')
p('El conjunto contiene 59 ocurrencias, incluida la carga como referencia. El parámetro Carrera_Apertura controla las mordazas y el conjunto móvil. Una regla iLogic limita el intervalo de 0 a 12 mm y ajusta la longitud de la hélice. La apertura radial es Carrera_Apertura · tan(12°).')
tab(['Carrera axial','Apertura por lado','Longitud de resorte','Interferencias móviles'],[[str(s)+' mm',f(v['apertura_derecha_mm'],3)+' mm',f(v['altura_resorte_mm'],3)+' mm',str(len(v['interferencias']))] for s,v in V.items()],[105,130,140,CW-375])
p('El análisis completo de fijaciones deja únicamente 28 solapes asociados a la representación simplificada de roscas: tornillos contra tuercas o taladros de diámetro menor. No quedan choques geométricos no previstos. El conjunto de montaje con Eje_z.ipt tiene cero interferencias entre el eje y el gripper.')
aggregate={}
for item in M['componentes']:
    if item['referencia']:continue
    key=Path(item['archivo']).stem
    if key.startswith(('Tornillo','Tuerca')):key='Tornillería total'
    aggregate[key]=aggregate.get(key,0)+item['masa_kg']
important=['Mordaza_GrupoA','Actuador_AEVUZ_50_25_Cuerpo','Actuador_AEVUZ_50_25_Vastago','Resorte_Bloqueo_Cerrado','Cono_Bloqueo','Cono_Desbloqueo','Tornillería total']
rows=[[n.replace('_',' '),f(aggregate.get(n,0),3)+' kg'] for n in important]
remainder=M['masa_gripper_sin_carga_kg']-sum(aggregate.get(n,0) for n in important)
rows+=[['Soporte guías acople y piezas restantes',f(remainder,3)+' kg'],['Total gripper sin carga',f(M['masa_gripper_sin_carga_kg'],3)+' kg'],['Eje Z existente',f(M['masa_eje_Z_kg'],3)+' kg'],['Eje Z y gripper',f(M['masa_eje_y_gripper_kg'],3)+' kg']]
tab(['Conjunto de piezas','Masa'],rows,[CW*.73,CW*.27])
p('La masa del actuador se reparte entre cuerpo y conjunto móvil según el catálogo, y la del resorte se asigna por longitud teórica. Las otras masas se obtienen de la geometría CAD. El resultado supera ampliamente los 2 kg de eje Z más gripper usados en la Parte 2. Las verificaciones del robot que dependen de esa masa requieren actualización; esta memoria no acredita esas partes previas.',small)
newpage()

section('7 Resultados y condiciones de validez')
p('<b>Inciso A.</b> La geometría recibe exactamente el cilindro del Grupo A de 3 kg, Ø87,5 mm y 63,717 mm de altura. El apriete instalado de 965,35 N por mordaza supera los 938,86 N requeridos. El modelo de equilibrio de caras cóncavas admite fuerza y vuelco con S = 2 bajo los rozamientos y aceleraciones adoptados.')
p('<b>Inciso B.</b> El resorte Si-Cr d = 6,5 mm, D = 40 mm, Na = 11,5 y L0 = 130 mm desarrolla 616,56 N de precarga y 902,14 N al abrir. Se obtiene n estático = 1,965 y n de fatiga = 1,318. La guía es necesaria y está incluida. Deben mantenerse el tratamiento y las propiedades adoptadas.')
p('<b>Inciso C.</b> La presión mínima estimada es 6,083 bar. La regulación propuesta es 7 bar con alimentación suficiente y tope axial a 12 mm. Los 25 mm nominales del actuador no pueden utilizarse con este alojamiento y resorte.')
p('Para usar el modelo, abrir Gripper_GrupoA.iam y editar Carrera_Apertura entre 0 y 12 mm. La representación Isometrica muestra el exterior y Corte_A_A muestra el mecanismo interior. Gripper_GrupoA_Abierto.iam conserva una posición abierta independiente. Montaje_Gripper_Eje_Z.iam comprueba la interfaz con la pieza existente.')
p('Se entregan geometría nominal, verificación analítica e interferencias. La aceleración vertical y la interpretación de ambos conos solidarios al vástago requieren confirmación con la cátedra. No se ejecutó FEM ni el Generador de resortes de Design Accelerator. Los ajustes, tolerancias, clasificación de tornillería y comprobaciones locales deben cerrarse antes de fabricar.')
p('El archivo Robot_GrupoA.iam inspeccionado contiene la base y su tornillería, sin el eje Z. Por ello se entrega el montaje de interfaz por separado y se preserva el ensamblaje original del robot.')
p('Referencias',sub)
for text in [
 '1. Cátedra Mecanismos y Elementos de Máquinas. Guía N°7 Proyecto Integrador 2026. Tabla Grupo A y corte A-A.',
 '2. Proyecto Grupo A. Planilla Calculo_Dinamico_SCARA_GrupoA.xlsx y memoria de la Parte 2. Convención de ángulos absolutos.',
 '3. Cátedra. Teoría Clase 5 Mecanismos y Elementos de Máquinas 2026. Resortes, Wahl, estabilidad y Soderberg.',
 '4. FESTO. Compact cylinders ADVU/AEVU, catálogo ADVU_ENUS, edición 2018/05. Página 37, fuerzas, retorno y masas; tablas de dimensiones AEVU/AEVUZ. https://ftp.festo.com/public/pneumatic/SOFTWARE_SERVICE/Documentation/2020/US/ADVU_ENUS.PDF',
 '5. FESTO. Hoja de datos 157285 AEVUZ-50-25-A-P-A. Fuerza, carrera, presión y rosca de vástago.',
 '6. Shigley. Diseño en ingeniería mecánica, capítulo de resortes. Constantes del alambre Si-Cr según el cálculo de la Clase 5.',
 '7. Archivos entregados. Calculo_Gripper_GrupoA.xlsx; Resultados_Finales_CAD_GrupoA.json; verificacion_movimiento.json; Lista_Piezas_y_Masas.json.'
]:p(text,small)

def footer(canvas,doc):
    canvas.setFont('Arial',8);canvas.setFillColor(colors.HexColor('#555555'))
    canvas.drawString(50,27,'Mecanismos y Elementos de Máquinas 2026 · Grupo A · Gripper')
    canvas.drawRightString(W-50,27,str(doc.page))
filename=OUT/'Memoria_Calculo_Gripper_GrupoA.pdf'
SimpleDocTemplate(str(filename),pagesize=(W,H),leftMargin=50,rightMargin=50,topMargin=43,bottomMargin=44,title='Diseño del gripper SCARA Grupo A',author='Grupo A').build(story,onFirstPage=footer,onLaterPages=footer)
print(filename)
