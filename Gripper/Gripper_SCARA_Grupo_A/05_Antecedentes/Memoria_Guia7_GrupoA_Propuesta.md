# Diseño del gripper del robot SCARA

Grupo A | Guía 7 | Propuesta de cálculo del 9 de noviembre de 2026

## Alcance y resultado propuesto

Se propone un gripper de tres mordazas radiales, cierre por resorte y cono central, y apertura con el cilindro neumático indicado en la guía. Se desarrollan dimensiones iniciales, fuerzas, resorte y presión bajo hipótesis declaradas. Es un predimensionamiento para desarrollar el CAD; no equivale a diseño validado ni a plano de fabricación.

Resultado inicial: pieza de diámetro 87,5 mm y altura 63.7167 mm, resorte de alambre de 6 mm con precarga de 820 N y presión mínima estimada de 6.5188 bar. Se propone 7,5 bar de alimentación bajo los presupuestos de pérdidas explicados. Estos valores dependen del rozamiento y del mecanismo final.

## Datos y supuestos

| Parámetro | Valor | Carácter |
| --- | --- | --- |
| Masa máxima de pieza | 3 kg | Dato Grupo A |
| Diámetro de pieza | 87,5 mm | Dato Grupo A |
| Densidad | 7,83 g/cm³ | Dato guía |
| Forma | Cilindro macizo | Interpretación del corte |
| Cilindro | Festo AEVUZ 50 25 A P A | Referencia del dibujo |
| Carrera del cilindro | 25 mm | Identificación de referencia |
| Aceleración vertical | 1 m/s² | Hipótesis inicial |
| Seguridad sobre demanda de agarre | 2 | Criterio propuesto |
| Rozamiento mínimo pieza e insertos | 0,30 | Requisito propuesto para superficie limpia |
| Rozamiento cono lubricado | 0,10 | Hipótesis |
| Rendimiento adicional de guías | 0,90 | Hipótesis |

Se proponen insertos reemplazables de poliuretano con coeficiente mínimo de 0,30 en la condición real de uso. Este valor no se atribuye a un catálogo ni a una combinación de materiales sin identificar. Si la pieza está aceitada o cambia el contacto, se recalcula el diseño.

Se toma el Excel Calculo_Dinamico_SCARA_GrupoA.xlsx como fuente de alcance y movimiento: Cálculo SCARA B5 a B17 y B21, con R1 y R2 derivados en B24 y B25. Los datos de diámetro y densidad de la pieza provienen de la guía 7. Las entradas literales del Excel se leen directamente sin modificar el libro.

## A Geometría y fuerza de sujeción

### Dimensiones de la pieza

V = m/rho = 383,142 cm³ aproximadamente.

h = 4m/(rho pi D²) = 63.7167 mm.

Se conserva la banda de agarre del tercio superior mostrada en la guía: hc = h/3 = 21.2389 mm. La separación entre centro de masa y centro de esa banda es e = h/3 = 21.2389 mm.

### Cargas durante el movimiento

Se usan R1 = 0,475 m, R2 = 0,275 m, omega1 = 290 grados/s, omega2 = 315 grados/s y desaceleración de emergencia de 2850 grados/s². La hoja Cálculo SCARA define los ángulos de cada eslabón como absolutos. En coherencia con esa convención, se toman también las velocidades angulares de los eslabones como absolutas. Si B13 representa una velocidad articular relativa, esta cinemática debe sustituirse.

La posición de punta es r = R1 e1 + R2 e2, con orientaciones absolutas. Cada vector aporta aceleración tangencial y centrípeta. Una envolvente independiente de la postura resulta:

ah <= R1 raíz de [alfa1² + omega1^4] + R2 raíz de [alfa2² + omega2^4].

Para alfa1 = alfa2 = 49.7419 rad/s² se adopta ah = 42.5833 m/s² como cota. No se afirma que todos esos extremos ocurran simultáneamente en el ciclo real.

Fh = m ah = 127.7500 N; Fv = m (g + az) = 32,43 N.

F_resultante = raíz de (Fh² + Fv²) = 131.8020 N.

Momento por excentricidad de agarre: Mb = Fh e = 2.7133 N m.

I_pieza = m D²/8 = 0.00287109 kg m². Para predimensionar se supone alfa4 = alfa de emergencia; T4 = I_pieza alfa4 = 0.1428 N m. alfa4 es hipótesis nueva, no un requisito encontrado en la guía. El perfil real de A4 debe sustituirla.

### Modelo agregado de contacto

Se distribuyen tres mordazas a 120 grados con contactos cóncavos. Como primera reserva de capacidad frente a fuerza, vuelco y giro:

Q = F_resultante + Mb/r_ef + T4/r.

Se adopta r = D/2 = 43,75 mm y r_ef = r/2 = 21,875 mm, como brazo efectivo inicial del contacto repartido.

Q = 259.1015 N.

N_total requerido = seguridad Q/mu = 1727.3433 N.

N_total es la suma de las normales de las tres mordazas. Este modelo agregado presupone una distribución de contacto que debe resolverse con el DCL de las superficies finales. El brazo efectivo r_ef es una hipótesis del predimensionamiento, no una capacidad comprobada del contacto.

### Geometría inicial propuesta

| Elemento | Dimensión |
| --- | --- |
| Mordazas | 3 a 120 grados |
| Radio cerrado al contacto del inserto | 43,75 mm |
| Altura de contacto | 21.2389 mm |
| Cobertura de cada inserto | 90 grados con espacios entre segmentos |
| Sección inicial del brazo de mordaza | Ancho 25 mm y espesor 10 mm |
| Longitud libre inicial | 35 mm |
| Material de mordazas | SAE 1045 |
| Soporte propuesto | Aluminio con guías resistentes al desgaste |
| Semiángulo del cono respecto de Z | 7,5 grados |
| Recorrido axial útil | 6 mm |
| Holgura diametral abierta | 1.5798 mm |

La apertura proviene de Δr = recorrido axial por tan(beta). Las cotas son propuestas de partida, no medidas de un dibujo sin escala. Debe reservarse esa holgura para tolerancias de pieza, insertos y guías.

Las guías radiales deben absorber las cargas laterales, evitando transmitirlas al vástago. El cono de desbloqueo debe garantizar apertura positiva de las mordazas. Se limita mecánicamente el recorrido útil a 6 mm; los 25 mm del cilindro no se aplican íntegramente al resorte.

Para predimensionar el brazo de cada mordaza se adoptan 1500 N radiales y 35 mm de vuelo: M = 52500 N mm. Con sección 25 por 10 mm, W = 416,67 mm³ y sigma nominal = 126 MPa. Esta estimación de flexión no cierra resistencia combinada, contactos, alojamientos, guías ni tornillos; esos detalles requieren geometría final.

## B Resorte y precarga

### Relación entre cono y mordazas

Con beta = 7,5 grados y phi = arctan(0,10) = 5,7106 grados:

F_resorte requerido = N_total tan(beta + phi)/eta_guías = 450.5352 N.

Se adopta precarga Fpre = 820 N en la posición menos comprimida del intervalo útil.

N_total disponible = eta_guías Fpre/tan(beta + phi) = 3143.8644 N.

El modelo da una capacidad superior a la demanda de 1727.3433 N. Con los demás supuestos constantes, el rozamiento mínimo requerido resulta 0.1648. La precarga mínima debe mantenerse considerando tolerancias, desgaste y relajación.

Como beta es mayor que phi, el cono ideal no es autoblocante con el rozamiento supuesto. La retención sin aire depende del resorte. El mecanismo debe cerrar al descargar aire y abrir cuando el cilindro vence la precarga. El sentido real del acoplamiento se resolverá para el AEVUZ de tracción. [1]

### Geometría del resorte

Se propone resorte helicoidal de compresión, alambre para resortes inicialmente ASTM A228, extremos cerrados y rectificados. G = 80000 N/mm² es un valor adoptado; se usarán las propiedades del material suministrado para cerrar resistencia y vida. Lee Spring identifica music wire entre los materiales para resortes de compresión. [2]

| Parámetro | Valor |
| --- | --- |
| Diámetro de alambre d | 6 mm |
| Diámetro medio Dm | 36 mm |
| Diámetro exterior | 42 mm |
| Diámetro interior | 30 mm |
| Índice C | 6 |
| Espiras activas Na | 12 |
| Espiras totales Nt | 14 |
| Longitud libre L0 | 140 mm |
| Carrera adicional útil | 6 mm |
| Guiado | Vástago o casquillo central |

k = G d^4/(8 Dm³ Na) = 23.1481 N/mm.

x0 = Fpre/k = 35.4240 mm.

Longitud montada con precarga = L0 - x0 = 104.5760 mm.

Fmax = Fpre + k por 6 = 958.8889 N.

Longitud a apertura máxima = 98.5760 mm.

Altura sólida aproximada = Nt d = 84 mm.

Reserva geométrica a espiras juntas = 14.5760 mm. La altura real a bloque y las tolerancias corresponden al fabricante.

La masa aproximada de alambre es 0,351 kg. El resorte necesita guía contra pandeo y un alojamiento alineado. El ajuste de precarga llevará bloqueo mecánico.

### Tensiones del alambre

Kw = (4C - 1)/(4C - 4) + 0,615/C = 1.2525.

Tau máxima = Kw 8 Fmax Dm/(pi d³) = 509.7238 MPa.

Tau a precarga = 435.8936 MPa.

Para el ciclo de apertura: tau_media = (tau_max + tau_pre)/2; tau_alternante = (tau_max - tau_pre)/2.

La resistencia admisible, la fatiga y la vida quedan pendientes del material real, tratamiento, acabado y cantidad de ciclos. No se asigna un coeficiente de seguridad resistente sin esos datos. El tornillo de precarga debe dimensionarse para la fuerza máxima y su unión real.

## C Presión de desbloqueo

El Festo AEVUZ es de simple efecto y tracción. La tabla de la familia para tamaño 50 da 999 N a 6 bar y documenta el resorte interno. No debe reemplazarse esa fuerza por la de un pistón ideal de área completa. [1]

Para calcular la tracción se toman pistón de 50 mm y vástago de 16 mm de la geometría de la familia:

A_anular = pi (50² - 16²)/4 = 1762.4335 mm².

Con 1 bar = 0,1 N/mm²:

p_min = (Fmax_resorte + F_resorte_interno + F_pérdidas)/(0,1 A_anular).

Se presupuestan 120 N para el resorte interno durante el recorrido y 70 N para pérdidas adicionales de apertura. Son hipótesis, no valores certificados del código exacto ni del cono definitivo.

p_min = (958.8889 + 120 + 70)/(0,1 por 1762.4335) = 6.5188 bar manométricos.

Se propone alimentación regulada de 7,5 bar disponibles en la cámara. La presión de trabajo admisible del código exacto y la fuerza del resorte interno deben confirmarse antes de cerrar la selección.

Se plantea desbloquear con la pieza ya apoyada. Si el proceso requiere abrir con la pieza suspendida o durante la máxima solicitación, debe calcularse expresamente la fuerza de extracción de los conos en ese estado. El presupuesto de 70 N no demuestra esa condición.

## Integración con el robot

El presupuesto anterior reservaba 2 kg para Z y gripper. El resorte aporta unos 0,351 kg; cilindro, mordazas, soporte y husillo también consumen esa masa. La masa e inercia del conjunto final deben actualizar el cálculo del robot.

El resorte necesita aproximadamente 105 mm de alojamiento axial en agarre, además de sus asientos, cono y soporte. La geometría deberá adaptarse; no se afirma que el resorte quepa en el esquema original sin modificaciones.

## Estado para cierre definitivo

| Apartado | Desarrollo disponible | Pendiente |
| --- | --- | --- |
| A Geometría | Pieza, contacto, cotas y envolvente dinámica | CAD, reparto de contacto, guías, uniones y tolerancias |
| B Resorte | Precarga, k, longitudes y tensiones | Material, resistencia, fatiga y ajuste |
| C Presión | Ecuación y resultado condicionado | Datos exactos del cilindro y pérdidas del mecanismo |

No se ejecutaron ensayos, simulaciones ni validaciones. La propuesta debe actualizarse si cambian cinemática, rozamientos o geometría.

## Fuentes

[1] Festo Compact cylinder ADVU AEVU, catálogo abril 2024, familia AEVUZ, fuerzas de simple efecto y dimensiones. https://www.festo.com/media/pim/753/D15000100121753.pdf

[2] Lee Spring Spring Materials. https://www.leespring.com/spring-materials

[3] Guía 7 del Proyecto Integrador año 2026, corte y tabla Grupo A.

[4] Memoria_Calculo_SCARA_Parte2_GrupoA.docx, datos de masa, alcance y movimiento. Los supuestos nuevos se identifican en esta propuesta.

[5] Calculo_Dinamico_SCARA_GrupoA.xlsx, hoja Cálculo SCARA, entradas B5 a B21, derivadas B24 a B35 y convención de ángulos de la fila 38. Fuente principal de datos de movimiento y alcance.
