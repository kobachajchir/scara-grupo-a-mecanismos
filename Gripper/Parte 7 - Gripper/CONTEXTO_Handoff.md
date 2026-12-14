# Contexto para continuar — Parte 7: Gripper del Robot SCARA (Grupo A)

## Planos y skill técnica - 11/11/2026

Se adaptó la skill indicada por el usuario, `D:\MCPs y Skills\fusion-technical-sheets`, para Inventor y Fusion, formatos ISO/personalizados, orientación y escalas por vista. La copia del proyecto está en `.agents/skills/fusion-technical-sheets`; se conservó un ZIP original en la carpeta D del usuario. Se probaron A4 vertical, A3 horizontal y 230 × 330 mm en Inventor.

Planos vigentes: `Planos/Planos_Gripper_GrupoA_A4.pdf`, 23 hojas A4 vertical. Incluye siete de conjunto (vistas, isométrica, corte nativo A-A, despiece, lista de piezas y abierto antes de tomar/carga tomada) y dieciséis de piezas. Fuentes editables: dos IDW, libros JSON, CSV y derivados documentales. Paquete: `Entrega_Planos_Gripper_GrupoA_A4.zip`. Leer `Planos/LEEME_Planos.md`.

Se verificaron 54 cotas nativas vinculadas y se revisaron las páginas renderizadas. Las cotas envolventes no sustituyen la definición completa de fabricación: faltan tolerancias/ajustes/roscas. El resorte se presenta mediante sus datos funcionales nominales, no mediante cotas automáticas sobre la silueta spline. Los maestros IAM conservaron sus hashes; no se modificó el diseño ni se adoptó un resorte de catálogo.

El servidor MCP fue trasladado a `D:\MCPs y Skills\inventor-mcp`; el puente `modelar_mcp.py` contempla la ruta actual y la antigua. El traductor PDF de Inventor redondea MediaBox a puntos enteros; el libro unificado normaliza solo el papel a 210 × 297 mm sin escalar la geometría.

## Revisión vigente: compacto de aluminio, 10/11/2026

Se atendió el pedido de acortar brazos, respetar Grupo A, agregar manguera y animar el agarre. Abrir `Modelo 3D/Gripper_GrupoA_Compacto.iam` y leer `Modelo 3D/Compacto/LEEME_Compacto.md`. Las secciones siguientes son históricas si contradicen esta revisión.

Carga real por volumen y densidad: 3 kg, Ø87,5 mm, h63,717 mm, agarre en el tercio superior. Bastidor y dedos Al 6061-T6; zapatas, conos y lengüetas de acero. Brazo conservador 83,819 mm. Resorte Si-Cr d7/D60/Na3/nt5, L0=62, cerrado45, abierto39, bloque35 mm; k36,358 N/mm. Carrera6 mm, β12°, apertura1,275 mm por lado. Apriete967,735 N por mordaza, precarga618,082 N, presión mínima5,666 bar y regulación7 bar. Seguridad estática del resorte1,863, fatiga1,328. Flexión del dedo con Kt2: seguridad2,130.

Masa del gripper sin carga2,7996 kg; con eje Z3,4176 kg. Revisar el supuesto de2 kg de Parte2. No se modificó el robot original. Racor G1/8 y mangueraPU6x4, curvaR24; entrada al lado del vástago. Resorte cierra, cilindro en tracción abre.

Evidencia CAD: 63 ocurrencias, 45 restricciones sanas, 30 referencias resueltas, carga3 kg sin masa forzada. Sin choques inesperados en cinco posiciones de0 a6 mm; se identifican26 pares de solapes de roscas simplificadas. Interfaz con ejeZ sin interferencias.

Memoria vigente: `Memoria de Calculo/Memoria_Calculo_Gripper_GrupoA_Compacto.pdf`, 6 páginas. Planilla `Calculos/Calculo_Gripper_GrupoA.xlsx` actualizada y reconciliada con cálculo independiente. Animación de79 fotogramas nativos: `Modelo 3D/Compacto/Animacion/Animacion_Agarre_GrupoA.gif`; abre, desciende, cierra, eleva, deposita, libera y se retira. Escena nativa `Modelo 3D/Animacion_Agarre_GrupoA.iam`. También hay ensamblaje abierto, STEP y montaje con ejeZ. Paquete: `Entrega_Gripper_GrupoA_Compacto.zip`.

No se ejecutó el Generador de resortes ni FEM; no hay DOCX. La hélice paramétrica no equivale a una verificación en Design Accelerator. Confirmar az10 m/s², β12° y lectura de conos con cátedra; completar tolerancias/planos y revisar Parte2. Tiempos de la animación ilustrativos, sin simulación dinámica.

## Actualización del modelado del 10/11/2026

El usuario autorizó expresamente utilizar `Modelo 3D/`, reemplazando la restricción histórica de este archivo. El gripper está modelado mediante MCP en Inventor 2027: `Modelo 3D/Gripper_GrupoA.iam`, conjunto abierto, STEP, capturas y montaje de interfaz con `Eje_z.ipt`.

La planilla se actualizó y la memoria de los incisos A, B y C está en `Memoria de Calculo/Memoria_Calculo_Gripper_GrupoA.pdf` (8 páginas). Leer primero `Modelo 3D/LEEME_Gripper.md`. Los datos que siguen en este traspaso son históricos si contradicen los entregables finales.

Cambios finales: L0 = 130 mm; precarga 616,56 N; apriete 965,35 N por mordaza; presión mínima estimada 6,083 bar; brazo conservador de flexión 144,912 mm. Se consideran las velocidades absolutas de ambos eslabones, según la convención de Parte 2. El retorno interno de 60 N se apoya en la curva del catálogo FESTO p.37. Se corrigió el conflicto de nombres Excel `n_mord` / `N_mord`, usando `num_mordazas` para el conteo.

El mecanismo tiene cero interferencias funcionales en 0, 3, 6, 9 y 12 mm; las fijaciones dejan únicamente solapes de roscas simplificadas. El montaje con el eje Z no presenta interferencias entre ambos conjuntos. La masa final del gripper es aproximadamente 5,317 kg sin carga, por lo que es necesaria la revisión de las partes previas del robot que suponían 2 kg para eje Z más gripper. No se modificaron los modelos originales del robot.

No se ejecutó FEM ni el Generador de resortes de Design Accelerator. La memoria entregada es PDF; no se generó un DOCX. Tampoco hay un vínculo Excel activo: las cotas se publicaron como parámetros de pieza. Las hipótesis restantes y el alcance de las verificaciones están documentados en la memoria y el LEEME.

---

Traspaso del chat de cálculo (10/11/2026). Leer este archivo y después `PLAN_Gripper.md`.

Raíz del proyecto (todas las rutas relativas parten de acá):
`C:\Users\kobac\OneDrive\Escritorio\Facultad\Mecanismos y elementos de maquinas\Trabajo Practico Integrador-20261110T200320Z-1-001\Trabajo Practico Integrador\`

---

## 1. Qué es el trabajo

Proyecto Integrador de Mecanismos y Elementos de Máquinas (UNER, Ing. Mecatrónica, 2026): robot SCARA del Grupo A. Las Partes 2 a 5 ya están hechas (base soldada, juntas atornilladas, rodamientos, caja planetaria y correa). **La Parte 7 es la Guía N°7: diseño del gripper.**

Enunciado (Grupo A: carga de 3 kg, Ø87,5 mm, 7,83 g/cm³; actuador FESTO AEVUZ 50-25 APA):
- **A)** Geometría del gripper para sujetar la carga máxima en la condición más desfavorable.
- **B)** Diseño y cálculo del resorte que genera la fuerza de bloqueo (precarga) y el apriete de las mordazas.
- **C)** Presión [bar] del cilindro neumático para desbloquear.

## 2. Estado actual

| Tarea | Estado |
|---|---|
| Lectura de la guía, la teoría y las partes previas | Hecho |
| Plan de implementación | Hecho → `Parte 7 - Gripper/PLAN_Gripper.md` |
| Planilla paramétrica (A, B, C) | **Hecho** → `Parte 7 - Gripper/Calculos/Calculo_Gripper_GrupoA.xlsx` |
| Hoja `Parametros` v1 para Inventor | Hecho (dentro de la planilla). Ya se envió a la sesión de CAD |
| Figuras (esquema, DCL, diagrama F-δ) | **Pendiente** |
| Memoria de cálculo `.docx` | **Pendiente** |
| Verificación del resorte con el Generador de resortes de Inventor | **Pendiente** |
| Modelo 3D en Inventor | **Pendiente**, en otra sesión ("Modelar gripper del SCARA en Inventor"). Está esperando que el usuario le diga que siga; el MCP de Inventor ya reconectó. Avisó que el skill está escrito para Inventor 2026 y que en la PC hay **Inventor 2027**: primero va a comprobar la conexión |

## 3. Funcionamiento del mecanismo (lectura del corte A-A de la guía)

Gripper **normalmente cerrado**: si se corta el aire, no suelta la carga.
- El vástago del actuador lleva solidarios el **cono de bloqueo** (exterior) y el **cono de desbloqueo** (interior). Entre ambos queda una ranura cónica a β del eje, por donde corren las lengüetas de las **2 mordazas** (L invertida, guiadas radialmente por el soporte).
- El **resorte de bloqueo** (compresión) se apoya entre la placa inferior del soporte y la arandela del **tornillo de precarga**, que va roscado al vástago. Tira del vástago hacia abajo, el cono de bloqueo empuja las lengüetas hacia adentro y las mordazas cierran.
- El **AEVUZ es de simple efecto en tracción**: con aire sube el vástago y comprime el resorte; el cono de desbloqueo abre las mordazas.
- **A confirmar con la cátedra:** que ambos conos vayan unidos al vástago.

## 4. Decisiones y supuestos adoptados (todos editables en la planilla)

| # | Decisión | Valor | Motivo |
|---|---|---|---|
| D1 | Aceleración vertical del eje Z | a_z = 10 m/s² | La guía no la da. **Confirmar con la cátedra** |
| D2 | Contacto mordaza-carga | Acero-acero, μ = 0,15; cara cóncava R 43,75, arco 90° | Conservador |
| D3 | Ángulo de la cuña β | **12°** (el esquema muestra ≈15°) | Con 15° la presión supera 6 bar |
| — | Roce en las caras cónicas | μc = 0,10 (conos rectificados y engrasados) | |
| — | Carrera de trabajo del vástago | 12 mm de los 25 → apertura de 2,55 mm por mordaza | Alcanza: repetibilidad del SCARA ±0,01 mm |
| D4 | Coef. de seguridad de agarre | S = 2 | |
| D5 | Material del resorte | Si-Cr (A = 2005, m = 0,108, G = 78 500 MPa) | Igual que el TP de la Clase 5 |
| — | Resorte interno del AEVUZ | F_ret = 60 N | **No figura en la hoja FESTO**: es una hipótesis |
| — | Rendimiento del cilindro y guías | η = 0,95 | |
| — | Condición de diseño | Frenado de emergencia (αf = 3·950 °/s²) con brazo extendido (R = 750 mm) + subida del eje Z | Mismo criterio que las Partes 2 a 5 |

## 5. Resultados (planilla, Grupo A)

**A — Apriete**
- h = 63,7 mm; zona de agarre h/3 = 21,2 mm.
- Aceleraciones: aₙ = 19,2, aₜ = 37,3, aₕ = 42,0 y vertical = 19,8 → **resultante 46,4 m/s²** → F_req = **139 N**.
- **N = 928 N por mordaza.**
- Vuelco: Mv = 2,67 N·m. Coeficiente combinado fuerza + vuelco (interacción elíptica) **n = 1,33**.
- Presión de contacto: 0,71 MPa.
- Mordaza (voladizo de 45 mm, sección 60 × 12, SAE 1045): σ = 29 MPa, **n = 10,7**.

**Cuña (β = 12°, φc = 5,71°)**
- F de cierre = 2·N·tan(β+φc) = **593 N** (es la precarga).
- No es autobloqueante (β > φc). La retención requiere 205 N, y la precarga la cubre con margen 2,9.

**B — Resorte de bloqueo**
- Alambre d = 6,5; D medio = 40 (De 46,5 / Di 33,5); Na = 11,5; nt = 13,5; extremos cerrados y amolados; C = 6,15; Kw = 1,245.
- **k = 23,8 N/mm**; **F1 = 593 N** (δ1 = 24,9 mm); **F2 = 878 N** (δ2 = 36,9 mm).
- Longitudes: **L0 = 129**, L1 (cerrado) = 104,1, L2 (abierto) = 92,1, Ls = 87,75 mm. Fuerza a bloque: 982 N.
- Tensiones: τ1 = 274 MPa, τ2 = 406 MPa; Sut = 1638, Ssy = 819 MPa.
- **n estático = 2,02**; n a bloque = 1,81.
- **Estabilidad:** L0/D = 3,2 > 2,63 → **requiere guía** (buje alrededor del tornillo M8, o alojamiento).
- **Fatiga (Soderberg):** τa = 66, τm = 340, Se = 200 MPa → **n = 1,34**.
- Frecuencia natural: 126 Hz. Masa del resorte: 0,44 kg.

**C — Cilindro**
- Área efectiva: 999 N / 0,6 MPa = 1665 mm² (vástago equivalente ≈ Ø19,5).
- F_cil = (F2 + F_ret)/η = 988 N → **p mínima = 5,93 bar** (verifica contra una red de 6 bar).
- **Regulación recomendada: 7 bar** (el cilindro admite 0,8 a 10 bar).

**Masa (riesgo):** el cilindro (0,74 kg) más el resorte (0,44 kg) ya suman 1,18 kg. Con el soporte, las mordazas y el eje Z, probablemente se superen los **2 kg de "eje Z + gripper"** supuestos en la Parte 2. Confirmar con la masa del modelo 3D y comentar el impacto en la memoria; no rehacer las partes anteriores salvo que lo pida la cátedra.

## 6. Archivos importantes

### Creados en este chat
| Archivo | Contenido |
|---|---|
| `Parte 7 - Gripper/PLAN_Gripper.md` | Plan completo. La **sección 7** son las instrucciones para el modelo de Inventor |
| `Parte 7 - Gripper/Calculos/Calculo_Gripper_GrupoA.xlsx` | Planilla con fórmulas vivas y nombres definidos. Hojas: `Resumen`, `Datos` (selector de grupo), `A_Apriete`, `Cuna`, `B_Resorte`, `C_Cilindro`, `Parametros` |
| `Parte 7 - Gripper/Calculos/generador/build_xlsx.py` | Genera la planilla (xlsxwriter). Uso: `python build_xlsx.py <pylib> <salida.xlsx> [valores.json]` |
| `Parte 7 - Gripper/Calculos/generador/eval_xlsx.py` | Evalúa las fórmulas sin Excel y produce `valores.json`, para que el archivo guarde valores en caché |
| `Parte 7 - Gripper/CONTEXTO_Handoff.md` | Este archivo |

Para regenerar la planilla, correr build → eval → build con el json. La PC **no tiene Excel ni LibreOffice**. Python 3.13 está en `C:\Users\kobac\AppData\Local\Programs\Python\Python313\python.exe` y le faltan librerías. Hay que instalarlas en una carpeta temporal: `python -m pip install --target <carpeta> xlsxwriter openpyxl python-docx matplotlib pymupdf`, y pasar esa carpeta como `<pylib>`. Si se edita la planilla en Excel, las fórmulas se recalculan solas.

### Hoja `Parametros` (vínculo con Inventor: Administrar → Parámetros → Vincular, celda inicial A2)
D_carga 87,5 · h_carga 63,72 · h_agarre 21,24 · R_contacto 43,75 · arco_contacto 90° · b_mordaza 60 · e_mordaza 12 · L_brazo 45 · beta 12° · carrera_vastago 12 · apertura_radial 2,55 · d_alambre 6,5 · D_resorte 40 · De_resorte 46,5 · Na_resorte 11,5 · nt_resorte 13,5 · L0_resorte 129 · L1_resorte 104,09 · L2_resorte 92,09 · Ls_resorte 87,75 · d_tornillo 8 (mm, salvo indicación).

### Fuentes de la cátedra y del proyecto
| Archivo | Para qué |
|---|---|
| `C:\Users\kobac\Downloads\Mobile Devices\Guia N°7- Proyecto Integrador Mec y Elem de Maq - Año 2026 .pdf` | Enunciado + corte A-A del gripper (1 página; el esquema es una imagen) |
| `C:\Users\kobac\OneDrive\Escritorio\Facultad\Mecanismos y elementos de maquinas\Teoria Clase 5 - Mec. y Elem. Maq. - año 2026.pdf` | **Teoría de resortes**: Wahl, flecha, estabilidad (2,63·D), fatiga (Soderberg, factores Ka…Kf, Se' = 0,5·Sut o 70 kgf/mm²), frecuencia crítica. Diapositivas 30–33: ejemplo del Generador de resortes de Inventor (formato a imitar) |
| `C:\Users\kobac\OneDrive\Escritorio\Facultad\Mecanismos y elementos de maquinas\Teoria Clase 4 Mec y Elem de Maq - Año 2026.pdf` | Hoja de datos de diseño del SCARA (inercias, payload + gripper) |
| `Parte 2 - Diseño/Calculos/Calculo_Dinamico_SCARA_GrupoA.xlsx` | Datos del robot: ω1 = 290 °/s, ω2 = 315 °/s, α = 950 °/s², factor 3, R 200–750, masa eje Z + gripper = 2 kg |
| `Parte 2 - Diseño/Memoria de Calculo/Memoria_Calculo_SCARA_Parte2_GrupoA.docx` | **Formato de memoria a seguir** (encabezado, tablas Magnitud/Expresión/Valor, figuras numeradas, conclusiones, referencias) |
| `Parte 3 - Juntas Atornilladas/Memoria de Calculo/Memoria_Calculo_Juntas_Atornilladas_GrupoA.docx` | Otro ejemplo de memoria (Grupo A, mismo estilo) |
| `Memoria_Calculo_Partes4y5_GrupoA.docx` (raíz) | Memoria de las Partes 4 y 5 |
| Hoja de datos FESTO AEVUZ-50-25-A-P-A (n.º 157285): https://ftp.festo.com/public/pneumatic/SOFTWARE_SERVICE/DataSheet/EN_US/157285.pdf | 999 N a 6 bar en tracción; 0,8–10 bar; vástago M12x1,25; 560 g + 72 g/10 mm; amortiguación elástica. **No da la fuerza del resorte interno** |
| `Eje_z.ipt`, `Robot_GrupoA.iam` (raíz) | Interfaz de montaje del gripper y ensamble del robot (los usa el chat de CAD) |
| `Shigley 9a ed.` y `Norton` en `...\Mecanismos y elementos de maquinas\` | Referencias bibliográficas (resortes: Shigley cap. 10) |

## 7. Qué falta hacer (orden sugerido)

1. **Figuras** → `Parte 7 - Gripper/Figuras/` (matplotlib, como las de `Parte 2 - Diseño/DCL/`):
   - esquema del mecanismo en posición cerrada y abierta;
   - DCL de la carga (aceleraciones, N, rozamiento, vuelco);
   - DCL de la cuña (lengüeta entre los conos: N, F_s, roce, β, φc);
   - DCL del vástago en el desbloqueo (F2, F_ret, p·A);
   - diagrama F–δ del resorte (F1, F2, Fsol, L0, L1, L2, Ls);
   - curva de β vs F de cierre y apertura (tabla de la hoja `Cuna`).
2. **Memoria** → `Parte 7 - Gripper/Memoria de Calculo/Memoria_Calculo_Gripper_GrupoA.docx`, con python-docx y el mismo estilo que la de la Parte 2:
   1. objetivo;
   2. datos;
   3. funcionamiento;
   4. A (aceleraciones, apriete, vuelco, mordaza);
   5. cuña;
   6. B (resorte estático, estabilidad, fatiga, frecuencia);
   7. C (presión);
   8. masa y verificaciones;
   9. comparación con el Generador de resortes de Inventor y con el FEM de la mordaza, si el CAD lo hace;
   10. conclusiones;
   11. referencias.

   Incluir las hipótesis D1 a D5 y la de F_ret, marcadas como "a confirmar".
3. **Generador de resortes de Inventor:** cargar F1 = 593 N, F2 = 878 N, d = 6,5, D = 40, L0 = 129, Si-Cr, montaje guiado con extremos paralelos fijos y carga de fatiga con granallado. Comparar con la planilla (en el TP de la Clase 5 la cátedra hace exactamente esto).
4. **Integrar lo que devuelva el CAD:** masa real, espacio disponible para el resorte (si no entra con 129 mm de L0, iterar d, D, Na en `B_Resorte` y volver a publicar `Parametros`) y capturas para la memoria.
5. Consultas para la cátedra: a_z; interpretación de los conos; ¿se acepta β = 12° en lugar del 15° del esquema?; fuerza del resorte interno del AEVUZ.

## 8. Notas de trabajo

- Responder en castellano. El usuario es estudiante de Ing. Mecatrónica y trabaja en grupo (Grupo A).
- La carpeta está en **OneDrive** y no es un repositorio git propio (el git detectado es el del home del usuario): **no hacer commits**.
- No tocar `Parte 7 - Gripper/Modelo 3D/` (es del chat de CAD), salvo para leer capturas.
- Herramientas de Inventor disponibles por MCP (`mcp__inventor__*`), con los skills `inventor-modeling` e `inventor-din-parts`. Ojo: hay Inventor 2027 instalado y el skill dice 2026.
