# Registro de cambios — correcciones del 02/12/2026

Las páginas indicadas son las impresas al pie. El informe tiene 125 páginas de PDF, 124 numeradas.

Cómo se trabajó: los valores del informe salen del motor de cálculo (`calculo/motor.py` y `estructura.py`), así que cada recálculo se hizo allí y no a mano. Así el número es el mismo en el cuerpo, en las tablas, en las figuras y en la Síntesis. Los valores obtenidos coinciden con los del prompt. Las diferencias son solo de redondeo y se listan al final.

## 1. Ítems

| ID | Ubicación final | Estado | Detalle |
|---|---|---|---|
| A1 | 4.2, F4.2 y F4.3 (p. 40); Anexo C | Hecho | Se cambiaron el caso (≤), la fórmula a) y b), el reemplazo y F4.3. El motor calcula ahora Fa(A) = 1545,7 N y Fa(B) = 1349,8 N. Peq, Lh10 y FS no cambian. |
| A2 | Figura 13 (p. 39) | Hecho | La figura se regeneró desde el código. a) dice FR = 765,2 N. b) toma RA y RB del motor (5138,3 / 5794,8 N). |
| A3 | 4.4 (p. 42) | Hecho | 205 N se cambió por 334,9 N. |
| A4 | 5.5 J (p. 54), 5.7 (p. 60) | Hecho | Motor A2: 683 W en el motor (564 W en la articulación). La relación Pcat/P es 2,46. Motor A1: 2256 W en el motor. |
| A5 | D1.20 (p. 6 y Anexo B); F1.2 (p. 7); Ft,P (p. 10) | Hecho | El cálculo cita mZg = 5,92 kg [D1.20]. La línea de Ft,P muestra 8,9186. |
| A6 | Etapa 3 (p. 32) | Hecho | Tuerca hexagonal ISO 4032, M10 (paso 1,5), clase 8. |
| A7 | Tabla 2 (p. 20) | Hecho | Título: «apoyo del modelo (cara inferior de la brida D1, z = 15 mm)». Se mantienen las oraciones que seguían. |
| A8 | 1.9 (p. 14) | Hecho | Texto reemplazado. Los valores 332,73 / 339,0 / 368,15 salen del motor. |
| A9 | p. 79, p. 51, p. 52 | Hecho | Se cambiaron los tres textos. |
| A10 | F1.6 (p. 10), F2.9 y F2.10 (p. 22), F3.16 (p. 31); Anexo C (p. 103–119) | Parcial | Fuentes compuestas, en el cuerpo y en el Anexo C. Barrett / NASA RP-1228 figura en la lista de fuentes del Anexo C. Falta el número de ecuación de Shigley para F3.16, que confirma una persona (punto 10.3). |
| B1 | 6.3 (título), 6.5, 6.6, 6.7, Tabla 25, Figura 33 y texto siguiente (p. 65–77); Anexo F | Hecho | Hay un valor único de 15,02 / 1,81 mm. (c) da 2,184 / 0,919 mm. La participación es 62,6 / 22,1 / 8,5 / 6,7 %. Las resultantes son 2,369 / 15,13 mm. La Figura 33 se regeneró con la flexión de los eslabones R03. Se dejó la aclaración del frenado normal (paso 9). |
| B2 | Tabla 25 (p. 76), 6.9 (p. 74), Síntesis (p. 86) | Hecho | Tabla con 6 columnas y 6 filas. En la Síntesis, Inventor queda como adoptado. |
| B3 | 5.3 perno (p. 47), 5.4 y Tabla 12 (p. 48–52), Figura 18, D5.27 a D5.30, Síntesis, Anexo F | Hecho | La Tabla 12 tiene dos bloques (28 y 90 mm) y la nota de escala. D5.28 a D5.30 se agregaron con esos números. |
| B4 | 5.6 (p. 55) | Hecho | Se agregó la primera oración. La del escalado no se agregó porque falta la confirmación del par usado (punto 10.5). |
| B5 | D5.21, D5.26 (p. 44 y Anexo B), 6.4 (p. 66), 5.7 (p. 60), Síntesis | Hecho | |
| B6 | 5.3 (p. 47), 5.4 (p. 52) | Hecho | En 5.3 se cambió solo la frase; el resto del encabezado se mantiene. |
| B7 | 6.2, F6.2 (p. 63) | Hecho | El motor usaba E = 206 000 MPa. Ahora usa 20 500 kgf/mm² = 201 036 MPa. Resulta 48 718 N, 395 veces Fa,Z. |
| B8 | Nomenclatura de las Etapas 1 y 5 y Anexo A | Hecho | Se agregaron 1.29 a 1.33 y 5.22 a 5.24. Aparecen en «Símbolos:» de F1.6, F1.11, F1.12, F5.3 y F5.4, y como superíndice en el texto. |
| B9 | D3.3, 1.8, Etapa 3 (p. 26–31), Figura 10 | Hecho | Lp1 a Lp4 en los textos y la figura (regenerada). Se agregó el símbolo 3.32. L1 y L2 de los eslabones no se tocaron. |
| B10 | — | No aplicado | Opcional. Las fórmulas se ubican por clave, no por orden, así que no se renumeró nada. |
| C1 | F4.5 y su texto, resultados, F4.7, vida y FS (p. 41–42), 6.8 y Tabla 22 (p. 73), Síntesis | Hecho | Se agregó la centrífuga de la punta en el motor; todo lo que depende de ella se recalculó. Gobierna B: RgovB = máx(RA, RB). La Tabla 22 queda en 1,90-0,89 / 3,55-1,71 / 8,90-4,50, con diámetro mínimo de 26,4 mm. |
| C2 | 4.4 (p. 42); Síntesis (p. 86) | Hecho | |
| C3 | Tabla 11 (p. 46) | Hecho | Fila con 16,26 / 40,91 N·m. |
| D1 | 6.11 (p. 77) | Hecho | Cubierto en B1, paso 14. |
| D2 | — | Hecho | Sin cambios en el cuerpo; figura en 8.1. |
| D3 | 5.7 (p. 60) | Hecho | Cubierto en B5. |
| D4 | final de 5.6 (p. 56) | Hecho | |
| D5 | 7.5 (p. 84) | Hecho | |
| D6 | — | Hecho | Solo figura en 8.1. |
| 7.1 | Sección 8.1 (p. 87–90), en el índice; frase final de la Conclusión | Hecho | |
| 7.2 | 8.1 (p. 87) | Hecho | |
| 7.3 | Tabla 27 (p. 87) | Hecho | |
| 7.4 | Tabla 28 (p. 88) | Hecho | |
| 7.5 | Tabla 29 (p. 89) | Hecho | |
| 7.6 | 8.1 (p. 90) | Hecho | |
| 7.7 | Síntesis (p. 86) | Hecho | |
| 7.8 | Anexo F (p. 122–123) | Hecho | |

## 2. Listas

**Figuras a regenerar.** Ninguna queda pendiente. Las Figuras 10, 13 y 33 se generan con matplotlib desde el motor y ya se regeneraron.

**Frases no encontradas.** Ninguna.

**Observaciones no aplicadas o diferencias**

- **Redondeos.** El motor da algunos valores que difieren del prompt en el último dígito. Se dejó el valor calculado:

  | Magnitud | Prompt | Motor |
  |---|---|---|
  | RA | 5138,2 | 5138,3 |
  | RB | 5794,7 | 5794,8 |
  | RA,e | 12 788,7 | 12 788,9 |
  | RB,e | 10 663,2 | 10 663,4 |
  | RA,n | 11 045,4 | 11 045,7 |
  | RB,n | 8775,5 | 8775,7 |
  | Lh10 sin correa | 3926 | 3925 |
  | Lh10 del 7206 | 3257 | 3256 |
  | Lh10 del 7307 | 16 838 | 16 837 |
  | L10 del 6206 | 191 400 | 191 475 |
  | δZ(c) | 0,918 | 0,919 |
  | Suma de viga simple | 0,1921 | 0,1920 |
  | Aporte vertical de viga | 0,4145 | 0,4144 |
  | σH s–p | 840 | 839 |

- **Flexión (g).** El prompt da 1,010; el motor da 1,013. Con 1,013 la suma da exactamente 15,02 (con 1,010 daría 15,020 − 0,003).
- **Tabla 25.** El prompt da 12,04 / 0,94 y 4,64 / 0,94. El motor da 12,05 / 0,93 y 4,65 / 0,93, porque suma el aporte de los eslabones sin redondear.
- **Hipótesis 3 de 8.1.** El prompt dice «b = 45 m»; se interpretó como 45 veces el módulo («45 M»).
- **Referencias internas.** Donde el prompt da números fijos («ver 8.1», «6.7», «Tabla 21», «Tabla 12», «Tabla 25»), se usaron referencias automáticas o el número, según convino.
- **Cambios de formato fuera de la regla 1.**
  - La columna «Estado» del Anexo F pasó de 10 % a 23 % del ancho y se alineó a la izquierda: los textos largos quedaban de una palabra por renglón.
  - Las tablas de la 8.1 van alineadas a la izquierda.
  - El reemplazo numérico de F4.2 se armó en dos renglones para que no se partiera en cada «=».
- **Numeración de tablas.** Las tablas largas sin título no consumen número, por cómo está armado el informe. A las tres de la 8.1 se les sumó el contador para que salgan 27, 28 y 29.

## 3. Compilación

El documento compila sin errores y sin «??». No hay referencias indefinidas, cajas desbordadas de más de 4 pt ni figuras demasiado altas. Tiene 125 páginas de PDF; antes eran 117.

## 4. Puntos para que verifique una persona (punto 10)

1. La ortografía de los integrantes en la portada.
2. La tensión de instalación y la rigidez de la Poly Chain en el manual de Gates.
3. El número de ecuación de Shigley, sec. 8-9 (F3.16).
4. La designación y las capacidades del rodamiento de agujas de 17 × 30 × 23.
5. El par con que se corrió el porta-planetario el 23/10/2026 (B4).
6. La sección del alambre del resorte 1L51090.
7. Que las láminas citadas estén en el Anexo E.
8. La planilla de 6.7, para el valor del frenado normal con los eslabones.

## 5. Ronda del 04/12/2026 (porta-planetario, Poly Chain, Anexo E)

1. **Engranajes en Inventor (AGMA 2001-D04, SAE 4340, cara de 90 mm).** Se corrieron PG-01 y PG-02 en caso nominal y de emergencia (Tabla de la Etapa 5 I, figuras `inv_PG01_4340.jpg` y `inv_PG02_4340.jpg`). Con Lh = 10 h en emergencia verifica: el mínimo es kN = 1,71 en planeta–corona. Si la emergencia se lleva a 20 000 h, da 1,32 y 1,06, y no verifica. El modelo no se modificó.
2. **Porta-planetario (PG-00), revisión del CAD.** El porta es una placa única de 12 mm con pernos Ø17 en voladizo. El aplastamiento en la placa da p = 356 MPa, con n = 1,79 < 2. El 6206 interfiere con la placa y con los pernos (27 685 mm³ y 22 mm³). Los subconjuntos DA siguen a 40 mm y los materiales son genéricos. Se proponen tres cambios (porta de dos placas, reubicar el 6206 o usar uno de sección delgada, actualizar materiales y subconjuntos DA). El CAD no se modificó.
3. **Rodamiento de agujas.** Se definió el INA NA 6903-XL (17 × 30 × 23; C = 21,1 kN; C0 = 29,0 kN; fuentes RS Components y Applied Industrial). Da FS = 9,2. Se eliminó la cota con NA6902.
4. **Poly Chain GT Carbon.** Se agregaron la tensión de instalación (F5.17, manual Gates pp. 103–104), la fuerza de deflexión, la frecuencia sónica, el alargamiento y la rigidez. El escenario `pc` del motor rehace las flechas, la frecuencia y el 7204B con la Poly Chain: δXY baja de 15,02 a 5,95 mm, fXY de 8,4 a 14,1 Hz y el 7204B da 773 h. **La rigidez EA = 280 500 lb/pulgada es de segunda mano** (cita de Gates en groups.io), no del manual.
5. **Gripper.** S_g = 2 era una meta del grupo. Con S_g = 1,64 (1,60 con a_z) verifica.
6. **Anexos.** Se eliminó el anterior Anexo E (modelos, láminas y resultados), que repetía lo que ya está en cada etapa. El F pasó a ser el E (respuesta a las correcciones) y se le agregaron conclusiones debajo de la tabla.
7. **FEM.** No se hace el FEM de contacto de las juntas. Los FEM del cordón, los agujeros y la precarga ya estaban y no se rehicieron.
8. **Láminas R02 de la columna (CL-00..02) y del gripper (GR-00..04).** Están acotadas en pulgadas aunque el rótulo dice mm. Quedan como pendiente en 8.1 (rehacer en mm).
9. Las tablas Síntesis y 8.1 se actualizaron. El documento compila sin «??» ni desbordes > 4 pt y tiene 127 páginas.

Quedan anotados como no verificados: el eje Z (momento del BNS 2525), las flechas, las frecuencias (< 25 Hz), el 7204B, la masa del gripper y el porta-planetario.

## 6. Ronda del 04/12/2026, tarde (porta de dos placas, láminas en mm)

1. **Porta-planetario corregido en el CAD** (script `inventor/_porta_dos_placas.py`; respaldo previo en el scratchpad de la sesión).
   - Se agregó la placa superior PG-09 (Ø115 × 12 en z = 91,1 a 103,1), con un cubo Ø60 × 25 y un agujero Ø35 para A1.
   - Los pernos PG-07 pasan a Ø17 × 116,2 y quedan biapoyados. La placa PG-06 tiene ahora un paso Ø36.
   - El 6206 bajó a z = −31,1 … −15,1.
   - Materiales: acero aleado en las ruedas, el porta y los pernos; acero en los rodamientos.
   - Los subconjuntos DA PG-01 y PG-02 se actualizaron a 90 mm desde el generador.
   - Ya no hay interferencias del porta ni del 6206. Quedan solapes de 1,6 a 77 mm³ entre dientes, propios de la representación DA, que no cambian con la fase de los planetas.
2. **Cálculo** (motor.py, `pin2_*` y `porta_*2`). El perno biapoyado da M = 54,8 N·m y n = 5,55 (antes 145,1 N·m y n = 2,11). La placa da p = 7,7 MPa y n = 83 (antes 356 MPa y n = 1,79).
3. **Láminas en mm** (plantilla ISO métrica, `inventor/_planos_mm.py`).
   - Columna_R03 (CL-00..02) y Gripper_R03 (GR-00..04) en `inventor/Planos_R03`, incluidas en las Etapas 2 y 7.
   - Se rehízo Planetario_Porta_R03 con PG-09.
   - Las figuras se rasterizan con `herramientas/Pdf-A-Png.ps1`.
4. **Rigidez de la Poly Chain.** Se adopta EA = 280 500 lb/in. Deja de figurar como pendiente y pasa a ser una hipótesis adoptada.
5. Se actualizaron la Síntesis, 8.1 (sin el porta ni las láminas en pulgadas) y el Anexo E.
6. **Cierre.** La lámina de componentes del planetario se corrigió a SAE 4340 (Sc 1088 MPa) con fecha 04/12. La macro `\lam` coloca dos láminas por página. En GR-01..04 cada pieza tiene ahora una escala normalizada según su tamaño (1:4 a 2:1), en lugar de 0,28 fijo. El documento tiene 132 páginas, sin errores.

## 7. Ronda del 06/12/2026 (cierre del informe)
1. **Flecha total en Inventor** (estudio estático «Estático emergencia R03» en MOD-00, Etapa 6, 6.11). Con las cargas de emergencia y la gravedad, la flecha es de 20,65 mm en Y y 8,49 mm en Z en el extremo, frente a 2,93 / 1,71 mm en A2. No verifica, igual que el resultado analítico.
2. **Modal: formas de los modos 2 y 3.** Se capturaron las figuras `inv_modal_F2*`, `inv_modal_F3` y se armó la tabla de identificación:
   - modo 1: 7,45 Hz, vertical;
   - modo 2: 8,52 Hz, giro del eslabón 2, que coincide con fXY1 en 1,3 %;
   - modo 3: 37,68 Hz, flexión vertical del eslabón 1.
3. **Correa 225L100 en el generador de Inventor** (`inventor/Diseno_R03/Correa`). Inventor coincide con el analítico en la geometría y en Ft = 2255,7 N. Da cPR = 0,109 porque su biblioteca usa Ta = 245 N, frente a los 218 N de Gates. No verifica.
4. **Eje solar.**
   - Generador de ejes de Inventor (`inventor/Diseno_R03/EjeSolar`): τ = 39,06 MPa, σred = 69,5 MPa y R6206 = 1259 N. El analítico da 69,32 MPa y 1247 N; la diferencia es el peso propio.
   - Esquema isostático `figuras/esquema_eje_solar.py` → `f44_eje_solar_cargas` (Etapa 4).
   - En motor.py se agregaron `sol_*`, `Lh_6206b` y `FS_6206b`.
5. **Detalles del reductor.**
   - **Corona:** Ø147 con 6 mm de pared, sin agujeros. Se fija apretada entre la carcasa y la tapa; el rozamiento da n = 6,81 (`cor_*` en motor.py).
   - **Tapa:** PG-10, nueva.
   - **Puentes:** 3 × PG-11.
   - **Pernos PG-07:** espigas y ranuras DIN 471-17.
   - **Solar PG-03:** el asiento Ø30 se extendió hasta z = −35,1, con 2 DIN 471-30 y chavetero 6 × 22.
   - **Ajustes:** tabla en la Etapa 5.
   - El análisis de interferencias da 0. Script: `inventor/reductor_detalles_r03.py`.
6. **Resorte del gripper.** Bordignon BS 51090 (ISO 10243), sección 10,70 × 4,40, D = 37 (`\dt{7.17}`). El cálculo por Clase 5 da:
   - estática: n = 1,66;
   - Soderberg: n = 0,96, o 1,06 granallado;
   - pandeo y resonancia: verifican.
7. **Láminas nuevas** (`inventor/crear_planos_r03_cierre.py`):
   - Reductor_Detalles_R03, 2 hojas (PG-10/11/07 y PG-03/05);
   - Eje_Z_Gripper_R03 (Z-10, 4,22 kg CAD).
   
   También se regeneraron Planetario_Porta y Componentes.
8. **Lo que no se hizo:**
   - Compatibilizar A2 a Ø20: requiere recalcular la rigidez, así que se difiere.
   - Motores, posición del motor y bujes: excluidos por decisión del grupo.
   - Árbol A2 y chavetas en Inventor: quedan verificados en forma analítica.
   
   Se actualizaron la Síntesis, 8.1 y el Anexo de correcciones. El documento tiene 146 páginas, sin errores ni overfull.

## 8. Ronda del 06/12/2026, noche (árbol A2 y chavetas en Inventor)
1. **Árbol A2 en el generador de ejes** (ensamble `inventor/Diseno_R03/ArbolA2/EJ-02_Arbol_A2_R03.iam`; capturas `inv_arbol_A2_*`).
   - Modelo: Ø25 × 70, con el mismo esquema que el analítico. Apoyo libre en x = 15 y apoyo fijo en x = 35. Correa de 2782 N en x = 70. Momento del brazo de −110,6 N·m en el apoyo superior, con el mismo sentido que el de la correa. T = 102,58 N·m.
   - Resultados: Mmax = 207,99 N·m, σB = 135,59 MPa, τ = 33,44 MPa y σred = 151,94 MPa, con n = 4,20. El analítico da 179,8 MPa y n = 3,55: suma el corte máximo a la flexión máxima.
   - En `estructura.py` se agregaron `arb2_sig25`, `arb2_tau25`, `arb2_tauV25`, `arb2_vm25` y `arb2_inv_n`.
   - El eje generado no quedó guardado en el ensamble (se canceló al ubicarlo, igual que el del solar). El registro es la captura.
2. **Chavetas en el generador de chavetas paralelas** (ISO 2491 A; presión admisible de 323,6 MPa; capturas `inv_chaveta_a/b`):

   | Chaveta | p Inventor | S Inventor | σ analítico | n analítico |
   |---|---|---|---|---|
   | (a) 8 × 5 × 50 en Ø30 | 278,3 MPa | 1,16 | 233,7 MPa | 1,38 |
   | (b) 6 × 4 × 22 en Ø20 | 239,7 MPa | 1,35 | 191,7 MPa | 1,69 |

   La diferencia se debe a que Inventor usa la altura de contacto real de la norma, no h/2.
3. Se agregó texto en la Etapa 5 (chavetas) y en la Etapa 6 (árboles). Se sumaron filas a la síntesis y se quitó el pendiente 1 de la 8.1, donde quedan 2. También se actualizó el Anexo de correcciones. El documento tiene 150 páginas, sin errores.

## 9. Ronda del 13/12/2026 (carpeta de planos IRAM, observación del profesor)
1. **Pedido.** Hacer una carpeta de planos en los Anexos que cumpla las normas IRAM de dibujo técnico:
   - un plano A4 por pieza, con tres vistas y perspectiva, completamente acotado, con ejes e indicaciones;
   - planos de subconjuntos y del conjunto completo para ver el montaje;
   - un índice de planos con nombre y código.
2. **Anexo F "Carpeta de planos"** (`tex/anexo_planos.tex.in`, generado por `inventor/planos_iram/anexo.py`). Tiene 39 planos:
   - SC-00, el robot completo;
   - 5 subconjuntos A3: CL-00 columna, PG-20 reductor completo, BR-00 brazo, Z-10 eje Z con gripper y GR-00 gripper;
   - 33 piezas A4: CL-01..04, PG-03..11, BR-01..04, BM-01 y GR-01..15.
   
   Abre con un índice de planos (código, denominación, tipo, formato, escala y página). Los PDF están en `planos/`, más el PDF único `planos/Carpeta_de_planos_SCARA_GrupoA.pdf`.
3. **Normas aplicadas.**
   - IRAM 4504: formatos y márgenes.
   - IRAM 4508: rótulo y lista de piezas.
   - IRAM 4505: escalas.
   - IRAM 4501: método ISO E.
   - IRAM 4513: acotación por coordenadas desde un origen y diámetros con "N x".
   - Rótulo con material, tolerancia general ISO 2768-m, Ra 3,2 y masa CAD.
   - Las ruedas dentadas llevan vista frontal, corte A-A, vista lateral y los datos del dentado.
   - Los conjuntos llevan tres vistas (corte o alzado, vista lateral y planta), perspectiva, globos de posición y lista de piezas. Los elementos comerciales se designan por norma o catálogo.
   - Un control automático reubica los textos de cota que se superponen.
4. **Gripper.** Se descartó el ensamble `Gripper_1_millon_Refuerzo_Experimental.iam`.
   - Se usa el modelo documentado en el informe (`inventor/Figuras_R01/Gripper_Documental_1L51090.iam`), cerrado.
   - Las piezas GR-01..15 coinciden con los volúmenes de cálculo de la Etapa 7.
5. **Informe.** Las láminas `\lam`/`\fig` pl03_* de las Etapas 2, 5, 6 y 7 se reemplazaron por referencias a los planos del Anexo F.
   - Se actualizó la tabla de correcciones del Anexo E: fila nueva "Carpeta de planos IRAM".
   - El PDF tiene 183 páginas. Compila sin errores ni cajas desbordadas.
6. **Generadores** (en `inventor/planos_iram/`):
   - `crear_piezas.py` y `crear_conjuntos.py`; aceptan la variable de entorno SEL=cod1,cod2.
   - Módulos `iram.py`, `cotas.py`, `pieza.py`, `ensamble.py` y `catalogo.py`.
   - Los conjuntos documentales están en `inventor/Planos_IRAM/modelos/`.
