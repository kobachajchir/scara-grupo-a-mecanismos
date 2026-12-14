# Plan de implementación — Parte 7: Gripper del Robot SCARA (Grupo A)

> Revisión vigente compacta: `Modelo 3D/Gripper_GrupoA_Compacto.iam`, piezas en `Modelo 3D/Compacto/`. Aluminio 6061-T6 con zapatas de acero, carga Grupo A sin cambios, brazos más cortos, masa sin carga 2,800 kg. Carrera 6 mm; resorte d7/D60/Na3, L0=62 mm. Se agregó manguera y animación completa de agarre. Leer `Modelo 3D/Compacto/LEEME_Compacto.md` y el encabezado del traspaso. Los valores del plan original siguientes son históricos.

> Estado posterior al modelado, 10/11/2026: existen el conjunto de Inventor 2027, posición abierta, STEP, montaje con eje Z, capturas, planilla final y memoria PDF de los incisos A, B y C. Ver `Modelo 3D/LEEME_Gripper.md` y la actualización inicial de `CONTEXTO_Handoff.md` antes de usar los valores preliminares de este plan. Los originales del robot se preservaron.

Guía N°7 — Proyecto Integrador, Mecanismos y Elementos de Máquinas 2026 (UNER).
Fuente del enunciado: `Downloads/Mobile Devices/Guia N°7- Proyecto Integrador Mec y Elem de Maq - Año 2026 .pdf` (1 página, con corte A-A del gripper).

El trabajo se divide en dos frentes que corren en paralelo:

| Frente | Quién | Entregables |
|---|---|---|
| **Cálculo y memoria** (secciones 1–6) | este chat | planilla Excel paramétrica, figuras, memoria `.docx` |
| **Modelo 3D en Inventor** (sección 7) | otro chat | piezas `.ipt`, ensamble `.iam`, resorte con Design Accelerator, plano |

El punto de contacto entre los dos es la **hoja `Parametros` de la planilla** (sección 5.1): es la única fuente de verdad de las cotas. Inventor la vincula (Administrar → Parámetros → Vincular) para que el modelo se actualice cuando cambie el cálculo.

---

## 1. Enunciado y datos (Grupo A)

| Dato | Valor |
|---|---|
| Carga máxima | 3 kg |
| Diámetro de la carga Ø | 87,5 mm |
| Densidad de la carga | 7,83 g/cm³ (acero) |
| Actuador neumático (dato de la guía) | FESTO AEVUZ 50-25 APA |

- **A)** Diseñar la geometría del gripper para sujetar la carga máxima en las condiciones más desfavorables.
- **B)** Diseñar y calcular el resorte que genera la fuerza de bloqueo (precarga) y la fuerza de apriete de las mordazas.
- **C)** Calcular la presión [bar] del cilindro neumático para desbloquear el gripper.

Derivados:
- Volumen V = m/ρ = 383,1 cm³ → altura del cilindro **h = 4V/(πØ²) = 63,7 mm**.
- Las mordazas toman la carga en el tercio superior: **zona de agarre h/3 = 21,2 mm**.

Datos del robot que se reutilizan (Parte 2, `Parte 2 - Diseño/Calculos/Calculo_Dinamico_SCARA_GrupoA.xlsx`):
R máx = 750 mm; ω1 = 290 °/s; ω2 = 315 °/s; α = 950 °/s²; factor de frenado de emergencia 3 → αf = 2850 °/s²; masa eje Z + gripper adoptada = 2 kg; carrera Z = 525 mm.

## 2. Funcionamiento del mecanismo (lectura del corte A-A)

Es un gripper **normalmente cerrado**: si se corta el aire, sigue sujetando la carga.

- El vástago del actuador baja por el centro del **soporte** y lleva solidarios dos conos: el **cono de bloqueo** (exterior, superficie interna cónica) y el **cono de desbloqueo** (interior, superficie externa cónica). Entre ambos queda una ranura cónica inclinada un ángulo β respecto del eje.
- Cada **mordaza** (2, en forma de "L" invertida) tiene una **lengüeta inclinada** que entra en esa ranura. El brazo horizontal de la mordaza desliza radialmente guiado por el soporte.
- El **resorte de bloqueo** (de compresión) trabaja entre la placa inferior del soporte y la arandela del **tornillo de precarga**, que está roscado al vástago. El resorte tira del vástago hacia abajo: el cono de bloqueo baja, empuja las lengüetas hacia el eje y las mordazas **cierran** sobre la carga.
- **Desbloqueo:** el AEVUZ es de simple efecto *tracción*. Con presión, retrae el vástago (lo sube) y comprime el resorte. Al subir, el cono de desbloqueo empuja las lengüetas hacia afuera y las mordazas **abren**.
- El tornillo de precarga permite ajustar la precarga del resorte (fuerza de apriete) en el montaje.
- Ángulo β medido en el esquema: ≈ 15° (a definir en el cálculo, ver 3.3).

> **A confirmar con la cátedra:** la interpretación de qué cono va unido al vástago. El nombre de cada cono y el sentido del resorte son consistentes con que ambos vayan unidos al vástago.

## 3. Modelo de cálculo

### 3.1 Condición más desfavorable (A)

Carga en el extremo del brazo extendido (R máx) durante el frenado de emergencia, en simultáneo con la aceleración vertical del eje Z:

| Magnitud | Expresión | Valor prelim. |
|---|---|---|
| Aceleración normal | aₙ = ω1²·R | 19,2 m/s² |
| Aceleración tangencial | aₜ = αf·R | 37,3 m/s² |
| Horizontal resultante | aₕ = √(aₙ²+aₜ²) | 42,0 m/s² |
| Vertical (subida del eje Z) | g + a_z (**a_z = 10 m/s², hipótesis**) | 19,8 m/s² |
| Resultante sobre la carga | a = √((g+a_z)² + aₕ²) | 46,4 m/s² |
| Fuerza a retener | F_req = m·a | 139 N |

La mordaza retiene por rozamiento. La dirección crítica es la aceleración horizontal **perpendicular** al eje de apriete, porque esa la toma solo el rozamiento.

### 3.2 Fuerza de apriete (A)

- N = S·F_req / (n·μ), con n = 2 mordazas, S = 2 y μ = 0,15 (acero-acero seco) → **N ≈ 930 N por mordaza**.
- Verificación complementaria del vuelco: la carga se agarra en h/3 y su CG está más abajo. M = m·aₕ·(h/3) ≈ 2,7 N·m, que deben resistir las caras de contacto (cupla de rozamiento sobre la altura h/3).
- Geometría de la cara de contacto: plana, o cóncava R = Ø/2, o en V (una V multiplica la fuerza de rozamiento por 1/sen(θ/2)). **Decisión abierta (D2).**
- Verificar también la presión de contacto y la flexión de la mordaza en "L" como voladizo (sección en el codo), en acero SAE 1045 o 4140.

### 3.3 Cuña cónica: relación resorte ↔ apriete (A/B)

Con φ = atan(μ_c), el ángulo de rozamiento en las caras de los conos:

- **Cierre** (el resorte aplica el apriete): F_s = n·N·tan(β + φ)
- **Retención** (la carga intenta abrir): si β < φ la cuña es **autobloqueante**. Si β > φ, el resorte debe sostener n·N·tan(β − φ).
- **Carrera:** carrera radial de mordaza = carrera del vástago · tan β.

| β | F_s cierre (μ_c = 0,15) | F_s ideal (sin roce) | Carrera radial con 25 mm |
|---|---|---|---|
| 10° | 622 N | 327 N | 4,4 mm |
| 12° | 695 N | 395 N | 5,3 mm |
| 15° | 808 N | 497 N | 6,7 mm |

Criterio para elegir β: que la carrera radial alcance para abrir con holgura (≥ 3–5 mm por lado) y mantener F_s, y por lo tanto la presión, lo más baja posible. Evaluar si conviene el autobloqueo (β < 8,5°) aunque exija más fuerza para desbloquear. **Decisión abierta (D3).**

### 3.4 Resorte de bloqueo (B)

Método de la Clase 5 (resortes helicoidales de compresión):
1. Fuerzas de trabajo: **F₁ = precarga** (gripper cerrado, F_s de 3.3) y **F₂ = F₁ + k·s**, con s la carrera de desbloqueo.
2. Espacio disponible: el diámetro interior del resorte debe ser mayor que el tornillo de precarga, y el exterior debe entrar en el alojamiento del soporte.
3. Índice C = D/d entre 4 y 12; coeficiente de Wahl K_w = (4C−1)/(4C−4) + 0,615/C; tensión τ = K_w·8·F·D/(π·d³).
4. Rigidez k = G·d⁴/(8·D³·N_a); flechas, longitud libre L₀, longitud a bloque, flecha máxima de trabajo con el margen de 1,1 de la cátedra.
5. Estabilidad: L₀ < 2,63·D (extremos guiados, apoyos paralelos).
6. **Fatiga** (cada ciclo de agarre es un ciclo de carga): τ_m, τ_a, límite de fatiga con los factores Ka…Kf y criterio de **Soderberg**; coeficiente de seguridad estático y a fatiga.
7. Frecuencia natural frente a la frecuencia de ciclado.
8. Material: alambre de acero para resortes DIN 17223 C, o Si-Cr como en el TP.
9. **Verificación con el Generador de resortes de compresión de Inventor**, igual que el TP de la Clase 5 (diapositivas 30–33), y comparación analítico vs Inventor.

### 3.5 Presión de desbloqueo (C)

- Fuerza que debe hacer el cilindro: F_cil = F₂ (resorte comprimido al final de la carrera) + roce en los conos al invertir la cuña (n·N·tan φ en el arranque) + **resorte interno de retorno del AEVUZ**, que empuja en el mismo sentido que el de bloqueo + roce de las guías de mordaza.
- Área útil en tracción: A = π(D_pistón² − d_vástago²)/4. Con Ø50 y vástago Ø16 (a confirmar) → A ≈ 1762 mm².
- p = F_cil / (A·η), con η ≈ 0,9.
- Orden de magnitud: 800–1000 N → **≈ 5–6,3 bar**. Objetivo de diseño: **≤ 6 bar** (red de aire típica).
- **Tomar de la hoja de datos FESTO:** diámetro del vástago, fuerza del resorte de retorno (inicio y fin de carrera), carrera, masa y cotas. Si la presión supera 6 bar, iterar con β, μ (pastillas) o S.

### 3.6 Verificaciones finales

- Masa del gripper (AEVUZ ≈ 0,6 kg + soporte + mordazas + conos) frente a los 2 kg de "eje Z + gripper" usados en la Parte 2. Si se pasa, informarlo y estimar el impacto en Mz.
- Coeficientes de seguridad: apriete (S), resorte estático y a fatiga, mordaza.

## 4. Decisiones abiertas

| # | Decisión | Propuesta por defecto |
|---|---|---|
| D1 | Aceleración vertical del eje Z (la guía no la da) | a_z = 10 m/s² (≈ 1 g), a confirmar con la cátedra |
| D2 | Cara de contacto de la mordaza y μ | Cóncava R 43,75 de acero, μ = 0,15; alternativa: pastilla de poliuretano (μ ≈ 0,4) o perfil en V |
| D3 | Ángulo de la cuña β | 12–15°, según la carrera y la presión resultantes |
| D4 | Coeficiente de seguridad de agarre S | 2 |
| D5 | Material del resorte | Si-Cr (como en el TP) o DIN 17223 C |

## 5. Entregables del frente de cálculo (este chat)

Carpeta: `Parte 7 - Gripper/`

### 5.1 Planilla `Calculos/Calculo_Gripper_GrupoA.xlsx`

- `Datos`: tabla de grupos de la guía con selector de grupo y datos del robot de la Parte 2.
- **`Parametros`**: cotas de diseño con nombre de parámetro de Inventor (columnas: nombre, valor, unidad, descripción). Es la que vincula el chat de CAD. Ver lista en 7.2.
- `A_Apriete`: aceleraciones, F_req, N, vuelco, mordaza.
- `Cuna`: relación F_s ↔ N, tabla de β, carrera.
- `B_Resorte`: diseño estático, estabilidad, fatiga (Soderberg).
- `C_Cilindro`: fuerza y presión.
- Todo con **fórmulas vivas**, no valores pegados, para poder cambiar el grupo o los supuestos.

### 5.2 Figuras `Figuras/`

- Esquema del mecanismo con la secuencia bloqueo/desbloqueo.
- DCL de la carga (aceleraciones y fuerzas de rozamiento).
- DCL de la cuña (lengüeta entre los conos: N, F_s, rozamiento).
- DCL del vástago para el desbloqueo (resortes, roce, presión).
- Diagrama F–δ del resorte.

### 5.3 Memoria `Memoria de Calculo/Memoria_Calculo_Gripper_GrupoA.docx`

Mismo formato que las memorias de las Partes 2 y 3: objetivo, datos, funcionamiento, A, B, C, verificaciones, comparación con Inventor (resorte y, si el chat de CAD lo hace, el FEM de la mordaza), conclusiones y referencias. Incluye capturas del modelo 3D que entregue el otro chat.

## 6. Orden de trabajo del frente de cálculo

1. Cerrar D1–D5 (con los valores por defecto si no hay respuesta de la cátedra).
2. Planilla: Datos → A → Cuña → **publicar la hoja `Parametros` v1** (desbloquea al chat de CAD) → B → C.
3. Generador de resortes de Inventor: cargar F₁, F₂, d, D, L₀ y comparar con la planilla.
4. Figuras.
5. Memoria.
6. Cuando llegue el modelo 3D: actualizar la masa real, insertar las capturas y revisar las cotas finales.

---

## 7. Frente Inventor — instrucciones para el otro chat

**Objetivo:** modelar en Autodesk Inventor 2026 el gripper del corte A-A de la Guía N°7, paramétrico y vinculado a la hoja `Parametros` de `Parte 7 - Gripper/Calculos/Calculo_Gripper_GrupoA.xlsx`, e integrarlo al robot existente.

**Herramientas:** usar el skill `inventor-modeling` (piezas paramétricas en Inventor 2026 a través del servidor MCP `mcp__inventor__*`) y `inventor-din-parts` para el tornillo de precarga, la arandela y la tornillería normalizada.

### 7.1 Contexto del proyecto

- Carpeta del proyecto: `Trabajo Practico Integrador/` (raíz con `Robot_GrupoA.iam`, `Ensamblaje_Robot.iam`, `Eje_z.ipt`, etc.).
- Las piezas nuevas van en `Parte 7 - Gripper/Modelo 3D/`.
- El gripper se monta en el extremo inferior de `Eje_z.ipt`. **Medir en ese archivo** el diámetro y la forma de la interfaz (brida o rosca) y usarlos para la tapa superior del soporte.
- Convención de las partes anteriores: nombres en castellano con guion bajo (`Brida_Sup.ipt`, `Caja_Planetaria.iam`).

### 7.2 Parámetros (vincular desde Excel; mientras no exista la v1, usar estos valores)

| Parámetro Inventor | Valor inicial | Descripción |
|---|---|---|
| `D_carga` | 87,5 mm | Diámetro de la carga |
| `h_carga` | 63,7 mm | Altura de la carga |
| `h_agarre` | 21,2 mm | Altura de contacto de la mordaza (h/3) |
| `beta` | 15 deg | Ángulo de la ranura cónica respecto del eje |
| `carrera_vastago` | 25 mm | Carrera del AEVUZ 50-25 |
| `apertura_radial` | carrera·tan(beta) | Recorrido radial de cada mordaza |
| `holgura_abierto` | 3 mm | Juego por lado entre la mordaza abierta y la carga |
| `d_tornillo` | 8 mm | Tornillo de precarga (M8, a confirmar) |
| `De_resorte`, `d_alambre`, `L0_resorte`, `Na_resorte` | del cálculo B | Resorte de bloqueo |
| `e_mordaza` | 15 mm | Espesor de la mordaza en el codo (a verificar) |

### 7.3 Piezas a modelar

1. `Soporte_Gripper.ipt`: carcasa (caja o tubo) con tapa superior para la interfaz del eje Z, alojamiento del AEVUZ, guías radiales para las mordazas y placa inferior de asiento del resorte con agujero pasante del tornillo.
2. `Mordaza.ipt` (×2, simétricas): "L" invertida con la lengüeta inclinada `beta`, el brazo horizontal guiado y la cara de contacto de altura `h_agarre` (cóncava R = D_carga/2 o según la decisión D2).
3. `Cono_Bloqueo.ipt`: cono exterior con la superficie interna a `beta`, unido al vástago.
4. `Cono_Desbloqueo.ipt`: cono interior con la superficie externa a `beta`, unido al vástago. Entre ambos conos queda la ranura en la que corre la lengüeta.
5. `Tornillo_Precarga` y arandela: del Centro de contenido (ISO 4762 / DIN 912 + arandela).
6. `Resorte_Bloqueo`: con **Design Accelerator → Resorte de compresión**, usando los datos del cálculo B. Sirve también como verificación cruzada.
7. `Actuador_AEVUZ_50-25`: descargar el CAD oficial de FESTO (pedirle al usuario que lo descargue, porque requiere su cuenta) o modelar una envolvente simplificada con las cotas de la hoja de datos.
8. `Carga_GrupoA.ipt`: cilindro Ø87,5 × 63,7, acero (ρ = 7,83 g/cm³), para comprobar visualmente el agarre.

### 7.4 Ensamble `Gripper_GrupoA.iam`

- Restricciones que permitan mover el mecanismo: el vástago traslada en Z; cada mordaza traslada radialmente. Usar una restricción de transición o parámetros para acoplar la carrera radial = carrera·tan(beta).
- Dos posiciones representativas: **Cerrado** (mordazas apretando la carga) y **Abierto** (vástago arriba, con holgura).
- Corte A-A que reproduzca la vista de la guía.
- Verificar interferencias en ambas posiciones (Analizar interferencia).
- Asignar materiales: acero SAE 1045 en mordazas y conos, aluminio 6061 en el soporte si alcanza la rigidez. Informar la **masa total** desde iProperties, porque el frente de cálculo la necesita (presupuesto de 2 kg con el eje Z).

### 7.5 Integración y extras

- Insertar `Gripper_GrupoA.iam` en `Robot_GrupoA.iam`, en el extremo de `Eje_z`.
- Opcional (suma a la memoria): FEM de la mordaza con la fuerza N del cálculo A aplicada en la cara de contacto y la reacción en la lengüeta.
- Plano de conjunto con el corte A-A, la lista de piezas y las cotas principales (como `Base_Empotramiento_PLANO.dwg`).
- Capturas en `Parte 7 - Gripper/Modelo 3D/`: isométrica, corte A-A cerrado y abierto, y el FEM si se hace.

### 7.6 Qué devuelve el chat de CAD al de cálculo

- Masa total del gripper y masa de cada pieza.
- Cotas reales (interfaz con el eje Z, espacio disponible para el resorte: diámetro y largo del alojamiento).
- Resultados del Generador de resortes y del FEM de la mordaza, si se hace.
- Capturas para la memoria.

---

## 8. Riesgos

- **La interpretación del mecanismo** (sección 2) condiciona todo el cálculo de la cuña. Validarla con la cátedra antes de cerrar la memoria.
- **El AEVUZ trae resorte de retorno propio**, que se suma al de bloqueo. Sin su hoja de datos, la presión de C queda subestimada.
- **μ acero-acero es bajo**: lleva a aprietes altos (≈ 930 N) y a un resorte grande. Si no entra en el soporte, pasar a pastillas o perfil en V.
- **La masa real puede superar los 2 kg** supuestos en la Parte 2. Eso afecta las cargas ya calculadas: informarlo y no rehacer las partes anteriores salvo que la cátedra lo pida.
