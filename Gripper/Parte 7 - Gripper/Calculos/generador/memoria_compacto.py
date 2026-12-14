"""Memoria de la revisión compacta. Cálculos independientes y capturas nativas."""
from pathlib import Path
import json
# Reutiliza únicamente las utilidades gráficas, sin ejecutar el informe histórico.
G=Path(__file__).resolve().parent
source=(G/'memoria_final.py').read_text(encoding='utf-8')
exec(compile(source.split("p('Diseño del gripper del robot SCARA',title)")[0],'utilidades_memoria','exec'))
R=json.loads((B/'Calculos/Resultados_Compacto_GrupoA.json').read_text(encoding='utf-8'))
M=json.loads((B/'Modelo 3D/Compacto/Lista_Piezas_y_Masas.json').read_text(encoding='utf-8'))
C=B/'Modelo 3D/Compacto/Capturas'
story=[]
p('Gripper compacto del robot SCARA',title)
p('Guía N°7 · Grupo A · Revisión del 10/11/2026',head)
p('Pinza normalmente cerrada, con cuerpo y dedos de aluminio 6061-T6, zapatas de acero y accionamiento de apertura FESTO AEVUZ-50-25. Esta revisión sustituye las dimensiones y resultados del modelo anterior de brazos largos.')
ims=[Image(str(C/n),width=208,height=234) for n in ['Compacto_Isometrica.png','Compacto_Lateral.png']]
story.append(Table([ims],colWidths=[CW/2,CW/2]));p('Vistas nativas de Inventor. En el lateral se aprecia la carga de mayor ancho que la mordaza.',caption)
tab(['Dato del Grupo A / revisión','Dimensión adoptada'],[
 ['Carga, diámetro y densidad','3 kg · Ø87,5 mm · 7,83 g/cm³'],
 ['Altura de la carga / zona de agarre','63,717 mm / tercio superior de 21,239 mm'],
 ['Ancho del dedo / ancho lateral del bastidor','60 mm / 80 mm'],
 ['Sección del dedo / brazo conservador','60 × 12 mm / 83,819 mm'],
 ['Reducción del brazo de cálculo','144,912 → 83,819 mm (-42,2 %)'],
 ['Masa sin carga / versión anterior',f(M['masa_gripper_sin_carga_kg'],3)+' kg / 5,317 kg (-47,3 %)'],
 ['Eje Z más gripper',f(M['masa_eje_y_gripper_kg'],3)+' kg; requiere revisar Parte 2']
],[CW*.55,CW*.45])
p('Se conserva el diámetro obligatorio de la tabla. La proporción visual se corrige acortando los brazos y el alojamiento del resorte. La carga tiene masa calculada por volumen y densidad, sin anulación de masa.',small)
newpage()

section('A · Cargas y fuerza de apriete')
p('Se mantienen los datos de Parte 2: L1 = 0,475 m; L2 = 0,275 m; velocidades absolutas ω1 = 290 °/s y ω2 = 315 °/s. Para frenado se adopta αf = 3 × 950 °/s². El peor caso conservador suma los módulos de las aceleraciones con los eslabones alineados. Se adopta az = 10 m/s², pendiente de confirmación por la cátedra.')
tab(['Magnitud','Expresión','Resultado'],[
 ['Altura de la pieza','h = 4m/(ρπD²)',f(R['altura_carga_mm'],3)+' mm'],
 ['Zona de contacto','hg = h/3',f(R['altura_contacto_mm'],3)+' mm'],
 ['Aceleración normal','an = ω1²L1 + ω2²L2',f(R['aceleracion_normal_m_s2'],3)+' m/s²'],
 ['Aceleración tangencial','at = αf (L1+L2)',f(R['aceleracion_tangencial_m_s2'],3)+' m/s²'],
 ['Aceleración horizontal','ah = √(an²+at²)',f(R['aceleracion_horizontal_m_s2'],3)+' m/s²'],
 ['Vertical / fuerza vertical','av = g+az / Fz = m av','19,81 m/s² / 59,43 N'],
 ['Fuerza resultante','F = m √(ah²+av²)',f(R['fuerza_resultante_N'],3)+' N'],
 ['Apriete mínimo por mordaza','Nmin = S F/(2μ)',f(R['normal_minima_por_mordaza_N'],3)+' N'],
 ['Apriete instalado','N = F1/[2tan(β+atan μc)]',f(R['normal_instalada_por_mordaza_N'],3)+' N'],
 ['Seguridad al deslizamiento','2 μ N/F',f(R['seguridad_deslizamiento'],3)]
],[142,218,CW-360])
p('Se adopta S = 2, rozamiento seco acero/acero μ = 0,15 y rozamiento lubricado en los conos μc = 0,10. Las zapatas de acero permiten mantener el par de materiales del cálculo. La fuerza de cierre del retorno interno del cilindro no se acredita como ayuda al agarre.')
story.append(ForceDiagram());p('Diagrama de cuerpo libre de la carga. Fh = 127,676 N, con dirección horizontal variable.',caption)
newpage()

section('Mecanismo, materiales y cotas funcionales')
p('El resorte comprimido entre el asiento fijo y la arandela inferior tira del tirante M8 hacia abajo. El cono exterior empuja las lengüetas hacia el centro y cierra las mordazas. Al entrar aire en la cámara del lado del vástago, el AEVUZ trabaja en tracción: suben vástago, tirante y conos, y el cono interior abre las lengüetas. Las guías restringen el movimiento de cada carro a su traslación radial.')
ims=[Image(str(C/n),width=220,height=247.5) for n in ['Compacto_Corte_Cerrado.png','Compacto_Corte_Abierto.png']]
story.append(Table([ims],colWidths=[CW/2,CW/2]));p('Corte cerrado y abierto. La tuerca con brida apoya bajo el diafragma del cono interior; una contratuerca la fija.',caption)
tab(['Elemento','Material / geometría funcional'],[
 ['Bastidor, dedos y guías','Al 6061-T6. Se adopta Sy mínima = 240 MPa.'],
 ['Zapatas, conos y lengüetas','Acero; zapatas secas y conos lubricados.'],
 ['Resorte','Alambre Si-Cr, Ø7; Ø medio 60; 3 espiras activas.'],
 ['Conos y carrera','β = 12°; tope axial de 6 mm. No es autobloqueante.'],
 ['Apertura','1,275 mm por lado; holgura diametral total 2,551 mm.'],
 ['Guía del resorte','Ø51,5 exterior / Ø47,5 interior; centra el resorte.'],
 ['Neumática','Racor G1/8; manguera PU Ø6 × Ø4; codo R24 mm.'],
 ['Interfaz eje Z','Brida original Ø50 × 10, cazoleta y tapa desmontable.']
],[148,CW-148])
p('El aluminio reduce la masa de los componentes estructurales. Se conserva acero en las superficies de apriete, en las cuñas y en las fijaciones. Los radios de raíz y las guías evitan que los dedos funcionen como láminas largas sin apoyo.',small)
newpage()

section('A · Flexión y equilibrio frente al vuelco')
p('El brazo del centro de gravedad respecto del centro del agarre es e = h/3 = 21,239 mm. El momento horizontal vale Fh e = 2,712 N·m. La flexión del dedo se comprueba con el brazo conservador del CAD, 83,819 mm; se aplica además Kt = 2 para representar de manera preliminar la concentración en la raíz.')
tab(['Comprobación del dedo de aluminio','Valor'],[
 ['Módulo resistente W = b t²/6','1440 mm³'],
 ['Tensión nominal σ = N L/W',f(R['tension_nominal_mordaza_MPa'],3)+' MPa'],
 ['Fluencia mínima adoptada / seguridad nominal','240 MPa / '+f(R['seguridad_nominal_mordaza'],3)],
 ['Concentración asumida Kt / seguridad corregida','2 / '+f(R['seguridad_mordaza_Kt_2'],3)]
],[CW*.69,CW*.31])
p('Para verificar fuerza y momento simultáneamente se utiliza el modelo de presión no negativa de la hoja Contacto_Concavo. Se toman cuatro regiones finitas por mordaza: 20° ≤ |θ| ≤ 43,292° y 6 ≤ |z| ≤ 10,619 mm, medidos respecto del centro de agarre. Las integrales dan Q = 0,6163; z̄ = 8,310 mm; ȳ = 22,482 mm; x̄ = 37,185 mm.')
p('Un campo de presión constante en cada banda, con pesos relativos 1 + a sθ + b sθ sz ± c sz, permite equilibrar las fuerzas y los momentos. sθ y sz valen ±1 y el signo del último término cambia entre mordazas. Una condición suficiente para cualquier dirección horizontal es H = √(U²+V²) &lt; 1 junto con q ≤ μ, aplicando S = 2 tanto a fuerzas como a momentos.')
tab(['Parámetro de interacción','Expresión','Resultado'],[
 ['Corte vertical q','S Fz / (2 N)',f(R['cociente_corte_normal_para_S2'],4)+' < 0,15'],
 ['U','S Fh/(2NQ) [1+(e+ȳ q/Q)/z̄]',f(R['contacto_U_S2'],4)],
 ['V','S Fh/(2N z̄) (e+x̄ q)',f(R['contacto_V_S2'],4)],
 ['H','√(U²+V²)',f(R['contacto_condicion_presion_positiva_S2'],4)+' < 1'],
 ['Cota de presión máxima','Campo de presión positivo',f(R['contacto_presion_maxima_cota_MPa'],3)+' MPa']
],[120,259,CW-379])
p('El equilibrio acredita la seguridad S = 2 bajo las hipótesis de contacto adoptadas. No sustituye un análisis elástico de las presiones ni una verificación FEM. Deben mantenerse las caras de agarre secas, la rigidez de apoyo y el ajuste de las zapatas. La concentración Kt = 2 es una hipótesis de dimensionado preliminar, no una medición del modelo.',small)
newpage()

section('B · Resorte de cierre de la revisión compacta')
p('Se rediseña el resorte para reducir la altura instalada. Se adopta alambre Si-Cr templado en aceite, G = 78 500 MPa, ρ = 7850 kg/m³, extremos cerrados y amolados. La geometría de Inventor representa una hélice con parámetros de carrera; las comprobaciones resistentes se efectúan con las ecuaciones de Clase 5.')
tab(['Magnitud','Expresión / criterio','Valor'],[
 ['Alambre / diámetro medio','d / D','7 / 60 mm'],
 ['Espiras activas / totales','Na / nt','3 / 5'],
 ['Diámetro exterior / interior','D+d / D-d','67 / 53 mm'],
 ['Longitud libre / a bloque','L0 / Ls = nt d','62 / 35 mm'],
 ['Longitud cerrada / abierta','L1 / L2','45 / 39 mm'],
 ['Rigidez','G d⁴/(8D³ Na)',f(R['rigidez_N_mm'],3)+' N/mm'],
 ['Precarga / fuerza máxima','k(L0-L1) / k(L0-L2)','618,082 / 836,228 N'],
 ['Índice / factor de Wahl','C = D/d / Kw','8,571 / 1,171'],
 ['Tensión mínima / máxima','Kw 8 F D/(πd³)','322,350 / 436,121 MPa'],
 ['Resistencia / fluencia en corte','Sut = 2005/d^0,108 / 0,5 Sut','1624,964 / 812,482 MPa'],
 ['Seguridad estática','Ssy / τmax',f(R['seguridad_estatica_resorte'],3)],
 ['Límite de fatiga corregido','Se = Ka Kb Kc Kd Ke Kf Se\' ',f(R['Se_resorte_MPa'],3)+' MPa'],
 ['Seguridad a fatiga','1/(τa/Se + τm/Ssy)',f(R['seguridad_fatiga_Soderberg'],3)],
 ['Reserva hasta bloque abierto','L2-Ls','4 mm'],
 ['Margen sobre flecha máxima','(L0-Ls)/(L0-L2)','1,174 > 1,1'],
 ['Estabilidad','L0/D','1,033 < 2,63']
],[137,232,CW-369])
p('Fatiga: Ka = 4,51 Sut^-0,265; Kb = 1,24 d^-0,107; Kc = 0,5; Kd = 1; Ke = 0,753; Kf = 1,2 por granallado; Se\' = 686,5 MPa. τa = 56,885 MPa y τm = 379,236 MPa. La fabricación debe incluir el tratamiento y el granallado supuestos para sostener esta comprobación.')
p('La relación L0/D indica estabilidad sin guía obligatoria; se incorpora una guía de centrado con holgura frente al diámetro interior del resorte. Su masa aproximada es 0,285 kg y la frecuencia natural calculada es 230,7 Hz, mayor que una frecuencia de ciclo orientativa de 1 Hz. No se evaluaron impactos ni resonancias del conjunto completo.',small)
p('No se ejecutó el Generador de resortes de Design Accelerator. La hélice nativa y el cálculo analítico no se presentan como una verificación de ese generador.',small)
newpage()

section('C · Apertura neumática y verificación del conjunto')
p('El AEVUZ-50-25 es de simple efecto y trabaja en tracción. Se utiliza el área equivalente conservadora de catálogo: 999 N a 6 bar → Aeq = 1665 mm². Se adopta eficiencia η = 0,95 y una cota de 60 N para el retorno interno, tomada de la curva del catálogo FESTO. El puerto modelado alimenta la cámara del lado del vástago, debajo del pistón.')
tab(['Comprobación','Resultado'],[
 ['Equilibrio de apertura','p Aeq η ≥ F2 + Fret'],
 ['Presión mínima',f(R['presion_minima_bar'],3)+' bar'],
 ['Presión de regulación adoptada','7 bar; máximo del cilindro 10 bar'],
 ['Carrera útil / carrera disponible','6 mm por tope / 25 mm de catálogo'],
 ['Reacción del tope a 7 bar',f(R['reaccion_tope_a_7bar_N'],3)+' N'],
 ['Tope Al, área y tensión media','455,531 mm² / 0,463 MPa'],
 ['Entrada de aire','G1/8, racor acodado y tubo PU 6 × 4 mm']
],[CW*.54,CW*.46])
story.append(ForceDiagram('cilindro'))
p('CAD: 63 ocurrencias con carga de referencia; comprobación en carreras 0 / 1,5 / 3 / 4,5 / 6 mm, sin interferencias inesperadas. Se distinguen 26 pares de solapes de roscas simplificadas. El montaje con el eje Z original presenta cero interferencias entre conjuntos. Se guardan modelo cerrado, abierto, STEP y escena de demostración.')
p('La animación reproduce apertura, descenso, cierre por resorte, elevación de la carga de 3 kg, depósito y liberación. Es una demostración cinemática con tiempos ilustrativos: no constituye una simulación dinámica ni de caudal neumático.',small)
p('<b>Pendientes:</b> confirmar az, β = 12° y lectura de los conos con la cátedra; revisar cargas y accionamientos de Parte 2 usando 3,418 kg para eje Z + gripper. Verificar el resorte en Design Accelerator y completar planos/tolerancias de fabricación. La masa incluye materiales CAD, masa de catálogo del cilindro (0,740 kg) y masa analítica del resorte.',small)
p('<b>Fuentes:</b> Guía N°7, Grupo A; Parte 2, cálculo dinámico SCARA; Teoría Clase 5 (resortes); FESTO, ficha 157285 y catálogo ADVU_ENUS.PDF, curva de retorno p.37. Al 6061-T6: límite conservador 240 MPa, ficha de producto Hydro. Resultados auditables: Resultados_Compacto_GrupoA.json, Verificacion_Compacto.json y Lista_Piezas_y_Masas.json.',small)
def footer(c,doc):
    c.setStrokeColor(blue);c.line(50,43,W-50,43);c.setFont('Arial',8);c.setFillColor(blue)
    c.drawString(50,29,'Mecanismos y Elementos de Máquinas 2026 · Grupo A · Revisión compacta')
    c.drawRightString(W-50,29,str(doc.page))
target=OUT/'Memoria_Calculo_Gripper_GrupoA_Compacto.pdf'
SimpleDocTemplate(str(target),pagesize=(W,H),leftMargin=50,rightMargin=50,topMargin=45,bottomMargin=55).build(story,onFirstPage=footer,onLaterPages=footer)
print(target)
