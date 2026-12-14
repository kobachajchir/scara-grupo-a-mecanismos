# INFORME TÉCNICO MAESTRO — Diseño y Verificación Mecánica de un Robot Manipulador SCARA RRPR de 4 GdL — Grupo A

**UNER — Facultad de Ciencias de la Alimentación** · Ingeniería en Mecatrónica, 4.º año · Cátedra: Mecanismos y Elementos de Máquinas · Ciclo lectivo 2026 · Autor: Matías Echeverría

> **Nota de fuentes.** Documento 2 (`mapa_calculos_scara_grupo_A_corregido.md`) se usó como referencia de procedimientos, ecuaciones y orden lógico. El Documento 1 (`Pasted text(20261112-044854).txt`, borrador) **no se encontró en el equipo**; en su lugar se utilizó el **inventario técnico obligatorio** (sección 9 del prompt maestro), que transcribe los valores del borrador. Todo valor que aparece sólo en el inventario y no tiene desarrollo en el mapa se marca como **RESULTADO REPORTADO**. No se agregaron datos, fórmulas ni resultados externos.

**Leyenda de estados:** ✅ VERIFICA ANALÍTICAMENTE · ❌ NO VERIFICA · ⚠️ PENDIENTE DE REVISIÓN · 🧪 PENDIENTE CAD-FEM · 🔧 OPTIMIZACIÓN PROPUESTA · 📄 RESULTADO REPORTADO

---

# PARTE A — Presentación del proyecto

**Objetivo.** Diseñar, dimensionar y verificar mecánicamente un SCARA RRPR (A1 rotación de hombro, A2 rotación de codo, A3 traslación vertical Z, A4 rotación de muñeca) para manipular una pieza cilíndrica de acero de 3 kg con un gripper neumático fail-safe.

**Requisitos de entrada (Grupo A):** payload 3.0 kg; actuador Z + gripper 2.0 kg (mp = 5.0 kg); R_máx = 750 mm; R_mín = 200 mm; carrera Z = 525 mm; λ1 = 16.6 kg/m; λ2 = 11.5 kg/m; ω1 = 290°/s; ω2 = 315°/s; α = 950°/s²; frenado de emergencia α_f = 3α.

**Metodología.** Requisitos → Modelo → Cargas → Selección → Dimensionamiento → Verificación → Optimización → Validación (con retroalimentación cuando una verificación falla: precarga D1/D2, rigidez y modal).

**Mapa de dependencias (del Documento 2, extendido con etapas 6–7 del inventario):**

```mermaid
flowchart TD
  A["1.1 Parámetros y geometría"] --> B["1.2 Cinemática y pose"]
  A --> C["1.3 Dinámica y cargas en base"]
  B --> C
  C --> D["2.1 Bulones y brida"]
  C --> E["2.2 Soldadura columna-base"]
  C --> F["3. Juntas precargadas D1/D2"]
  C --> G["4. Rodamientos A1"]
  C --> H["5.1 Planetario A1 + motor A1"]
  A --> I["5.2 Correa A2 + motor A2"]
  B --> I
  B --> J["6. Actuador Z, rigidez y modal"]
  C --> J
  I --> J
  J --> K["7. Gripper neumático fail-safe"]
  A --> K
```

---

# PARTE B — Desarrollo por etapas (síntesis)

| Guía | Contenido | Resultados que transfiere |
|---|---|---|
| 1 | Geometría, cinemática, dinámica, cargas en base | Mz, Mv, Fh, Fz, ω1, ω2, α_f, dp |
| 2 | Bulones M8 + brida SAE 1020 + soldadura columna–base | Verificaciones de anclaje |
| 3 | Juntas precargadas D1 (12.9) y D2 (8.8) | Precarga, par de apriete; fricción NO verifica |
| 4 | Rodamientos A1 en O (32007X / 7204B) + 6206 solar | Vidas y seguridad estática |
| 5 | Planetario 6:1 A1 + correa Paso L 2:1 A2 + motores | Pares/velocidades/potencias ideales |
| 6 | Actuador Z BSSP, rigidez, flechas, modal | Diagnóstico de flexibilidad, optimizaciones |
| 7 | Gripper fail-safe con cilindro FESTO | Presión requerida vs. disponible |

El desarrollo completo de cada etapa se encuentra en la Parte C, diapositiva por diapositiva.

---

# PARTE C — Desarrollo diapositiva por diapositiva

Formato por diapositiva: **A** Identificación · **B** Problema · **C** Datos · **D** Procedimiento · **E** Ecuaciones · **F** Resultados · **G** Verificación · **H** Interpretación · **I** Diseño visual · **J** Notas del orador · **K** Trazabilidad.

## BLOQUE 0 — INTRODUCCIÓN Y METODOLOGÍA

### Diapositiva 1 — Portada
- **A.** Bloque 0 · Título: *Diseño y Verificación Mecánica de un Robot SCARA RRPR*. Objetivo: presentar proyecto, institución y autor.
- **B–H.** No aplica (portada).
- **I.** Fondo azul oscuro (#0F2740) a sangre; a la derecha render isométrico real del conjunto (Blender, `01_Conjunto_Isometrica.png`); a la izquierda título 34 pt blanco, subtítulo "4 GdL — Grupo A" en azul técnico; franja inferior con UNER–FCA · Ing. Mecatrónica 4.º año · Mecanismos y Elementos de Máquinas · 2026 · Matías Echeverría. Etiquetas A1–A4 sobre el render no se superponen (el render es del modelo propio).
- **J.** "Vamos a recorrer el proceso completo de diseño del SCARA del Grupo A: desde los requisitos hasta las verificaciones y lo que todavía queda pendiente de validar."
- **K.** —

### Diapositiva 2 — Descripción del robot SCARA RRPR
- **B.** Definir qué robot se diseña y qué hace cada articulación antes de calcular.
- **C.** Configuración RRPR, 4 GdL.
- **D.** SCARA = *Selective Compliance Assembly Robot Arm*: rígido en Z, compliante en XY. A1 rotación del eslabón 1 respecto de la base (eje vertical); A2 rotación del eslabón 2 respecto del eslabón 1 (eje vertical); A3 prismática vertical (carrera Z); A4 rotación de la herramienta alrededor de Z.
- **H.** Los ejes de A1, A2 y A4 son paralelos y verticales → el peso no genera par en A1/A2, pero sí momento de vuelco en la base y flexión en eslabones.
- **I.** Izquierda: esquema cinemático simplificado vista lateral (base, columna, eslabón 1, eslabón 2, husillo Z, gripper) con símbolos de junta R (cilindro) y P (prisma) y flechas de sentido. Derecha: tabla A1–A4 (tipo, eje, función, transmisión).
- **J.** Remarcar que la elección SCARA busca alta rigidez vertical para pick-and-place.
- **K.** Alimenta todas las etapas.

### Diapositiva 3 — Requisitos generales del Grupo A
- **C.** Payload 3.0 kg; Z+gripper 2.0 kg; mp = 5.0 kg; R_máx 750 mm; R_mín 200 mm; carrera Z 525 mm; λ1 = 16.6 kg/m; λ2 = 11.5 kg/m; ω1 = 290°/s; ω2 = 315°/s; α = 950°/s²; a_z = 4.0 m/s².
- **H.** El anillo de trabajo 200–750 mm fija L1 y L2; las velocidades y la desaceleración de emergencia fijan las cargas dinámicas.
- **I.** Izquierda: vista superior del volumen de trabajo (anillo R_mín–R_máx sombreado, cotas). Derecha: tabla compacta de especificaciones.
- **J.** "Todos los números del proyecto se derivan de esta tabla."
- **K.** → 1.1, 1.2, 1.3, 7.

### Diapositiva 4 — Mapa general de cálculos
- **D.** Diagrama de dependencias (Parte A). Guía 1 es el nodo raíz: sus salidas Mz, Mv, Fh, Fz alimentan las Guías 2, 3, 4 y 5.1; la cinemática alimenta la correa A2 y la rigidez; la Guía 7 usa la masa de la pieza.
- **I.** Diagrama de bloques con 7 columnas coloreadas por guía y flechas etiquetadas con las magnitudes transferidas (Mz, Mv, Fh, Fz, ω, α_f).
- **J.** "Si cambia una masa en la Guía 1, cambian todas las verificaciones aguas abajo."
- **K.** Índice de trazabilidad.

### Diapositiva 5 — Metodología de dimensionamiento
- **D.** Ciclo: Requisitos → Modelo → Cargas → Selección → Dimensionamiento → Verificación → Optimización → Validación. Retroalimentaciones reales del proyecto: (i) fricción en D1/D2 no verifica → revisar precarga; (ii) frecuencias < 25–30 Hz → correa HTD 5M y árbol Ø45; (iii) validación CAD-FEM pendiente.
- **I.** Diagrama de proceso circular con flechas de retorno en rojo/ámbar marcando los tres lazos reales.
- **J.** Explicar que el proyecto no es lineal y que el informe muestra explícitamente dónde hay que volver.

## BLOQUE 1 — CINEMÁTICA Y DINÁMICA (GUÍA 1)

### Diapositiva 6 — Parámetros iniciales y geometría
- **B.** Fijar los datos que condicionan la geometría.
- **C.** R_máx = 750 mm; R_mín = 200 mm; λ1 = 16.6 kg/m; λ2 = 11.5 kg/m; mp = 5.0 kg; Z = 525 mm; a1 = 150 mm; a2 = 125 mm (📄 dimensiones de sección reportadas).
- **D.** Hipótesis: configuración planar RR; el alcance mínimo es |L1 − L2| y el máximo L1 + L2.
- **I.** Vista superior con brazo extendido (L1+L2 = R_máx) y brazo plegado (|L1−L2| = R_mín), cotas en mm.
- **K.** → Diap. 7.

### Diapositiva 7 — Dimensionamiento de eslabones
- **D.** 1) L1 y L2 desde el anillo de trabajo; 2) masas con densidad lineal; 3) CM en L/2 (distribución uniforme).
- **E.**
$$L_1=\frac{R_{\max}+R_{\min}}{2},\qquad L_2=\frac{R_{\max}-R_{\min}}{2},\qquad m_i=\lambda_iL_i,\qquad d_1=\frac{L_1}{2}$$
- **F.** L1 = 475 mm; L2 = 275 mm; m1 = 7.885 kg; m2 = 3.1625 kg; d1 = 237.50 mm.
- **G.** Comprobación: L1 + L2 = 750 mm ✓; L1 − L2 = 200 mm ✓.
- **H.** El eslabón 1 es más largo y pesado: domina la inercia propia, pero no la total (domina la punta, diap. 11).
- **I.** Dos barras acotadas con CM marcados (círculo partido) y masas.
- **K.** → 1.2, 1.3, 5.2.

### Diapositiva 8 — Modelo cinemático
- **D.** Marco fijo XY en A1. φ1 y φ2 se miden como **orientaciones absolutas** respecto de X (convención documentada en la fuente).
- **E.**
$$\mathbf P_2=L_1(\cos\varphi_1,\sin\varphi_1),\qquad \mathbf P=\mathbf P_2+L_2(\cos\varphi_2,\sin\varphi_2)$$
- **G.** ⚠️ Si φ2 fuese relativo (convención típica RR), la orientación del eslabón 2 sería φ1+φ2.
- **I.** Sistema XY, vectores L1 y L2, ángulos φ1 y φ2 ambos desde el eje X (arcos), nota "orientaciones absolutas".
- **J.** Insistir en la convención: condiciona el cálculo de velocidad relativa de A2 (diap. 36).

### Diapositiva 9 — Configuración crítica
- **C.** φ1 = 80°, φ2 = 97.5°.
- **E.** $\mathbf{CM}_2=\mathbf P_2+\frac{L_2}{2}(\cos\varphi_2,\sin\varphi_2)$, $d_2=\|\mathbf{CM}_2\|$, $d_p=\|\mathbf P\|$.
- **F.** P2 = (82.48, 467.78) mm; P = (46.59, 740.43) mm; d2 = 607.54 mm; dp = 741.90 mm.
- **H.** La pose casi extendida (dp ≈ 0.99·R_máx) maximiza los brazos de palanca respecto de A1 → máximas inercia, momento de vuelco y par de frenado: es la pose de peor caso para la base.
- **I.** Vista superior a escala con P2, CM2, P y radios d2, dp acotados.
- **K.** → 1.3.

### Diapositiva 10 — Velocidades y frenado
- **E.** $\omega_i=\dot\varphi_i\frac{\pi}{180}$, $n_i=\frac{60\omega_i}{2\pi}$, $\alpha_f=3\alpha$.
- **F.** ω1 = 290°/s = 5.0615 rad/s = 48.33 rpm; ω2 = 315°/s = 5.4978 rad/s = 52.50 rpm (📄); α = 950°/s² = 16.5806 rad/s²; α_f = 2850°/s² = 49.7419 rad/s² (factor ×3).
- **H.** El frenado de emergencia triplica todas las cargas inerciales: es el caso dimensionante.
- **I.** Gráfico ω(t) con rampas normal y emergencia (ilustrativo) + barras α vs α_f.

### Diapositiva 11 — Momento de inercia (Steiner)
- **E.** $I_{\mathrm{esl},i}=\frac{m_iL_i^2}{12}+m_id_i^2$, $I_{\mathrm{punta}}=m_pd_p^2$.
- **F.** I1 = 0.5930; I2 = 1.1872; I_punta = 2.7520; **I_total,1 = 4.5323 kg·m²**.
- **H.** La carga en punta aporta ≈ 60.7 % de la inercia: reducir la masa del actuador Z/gripper es la palanca más efectiva.
- **I.** Barras de contribución (valores fuente) + esquema de traslado de ejes.

### Diapositiva 12 — Par de frenado y fuerzas inerciales
- **E.** $M=I\alpha$; $F_h=\alpha_f(m_1d_1+m_2d_2+m_pd_p)$; $F_c=m_p\omega_1^2d_p$.
- **F.** M_normal = 75.15 N·m; **Mz = 225.445 N·m = 22 981.17 kgf·mm**; Fh = 373.24 N = 38.05 kgf (93.15 + 95.57 + 184.52 N); Fc = 95.03 N.
- **G.** ⚠️ Modelo simplificado de masa rotante en A1; Fh suma módulos (conservador, no vectorial).
- **I.** DCL vista superior: Mz en A1, fuerzas tangenciales en CM1, CM2, P; Fc radial en P.

### Diapositiva 13 — Cargas gravitatorias y vuelco
- **E.** $F_z=g(m_1+m_2+m_p)$; $M_v=g(m_1d_1+m_2d_2+m_pd_p)$.
- **F.** Fz = 157.43 N = 16.05 kgf; Mv = 73.61 N·m = 7503.52 kgf·mm.
- **I.** Vista lateral: pesos en d1, d2, dp y momento de vuelco en la base.

### Diapositiva 14 — Resultante de solicitaciones en base
- **F.** Tabla: Fz 157.43 N (16.05 kgf); Fh 373.24 N (38.05 kgf); Mv 73.61 N·m (7503.52 kgf·mm); Mz 225.445 N·m (22 981.17 kgf·mm).
- **H.** Mz es la solicitación dominante (3× Mv): gobierna bulones, juntas, planetario.
- **I.** DCL isométrico de la base con las 4 acciones + tabla.
- **K.** → Guías 2, 3, 4, 5.1.

## BLOQUE 2 — BASE, ANCLAJES Y SOLDADURA (GUÍA 2)

### Diapositiva 15 — Geometría del anclaje
- **C.** Base tipo Epson LS3-B/LS6-B; 6 × M8 clase 10.9 (Sp = 830 MPa); agujeros Ø9; brida SAE 1020 (σf = 210 MPa), t = 12 mm, Kt = 2.3; r_máx = 88.46 mm; Σri² = 39 750 mm²; n_t = 3.
- **H.** El bulón de esquina (r_máx) es el más solicitado al corte por torsión.
- **I.** Planta del patrón de 6 bulones con r_máx acotado y bulón crítico destacado en naranja; sección de brida.

### Diapositiva 16 — Distribución de esfuerzos en bulones
- **E.** $V_{\mathrm{total}}=\frac{M_zr_{\max}}{\sum r_i^2}+\frac{F_h}{N}$; $T=\frac{M_v}{n_tL_x}$.
- **F.** V_torsión = 501.70 N; V_directo = 62.21 N; V_total = 563.91 N; T = 188.74 N.
- **G.** Suma escalar conservadora. L_x 📄 (no dado en el mapa).
- **I.** Patrón con vectores de corte tangenciales ∝ r y vector Fh/N; bulón crítico.

### Diapositiva 17 — Verificación del bulón M8
- **E.** $\sigma_t=T/A_s$, $\tau=V/A_s$, $\sigma_{VM}=\sqrt{\sigma_t^2+3\tau^2}$, $n=S_p/\sigma_{VM}$.
- **F.** As = 36.6 mm²; σt = 5.16; τ = 15.41; σVM = 27.18 MPa; **n = 30.54** ✅.
- **H.** Gran reserva: el M8 está sobredimensionado para la carga; su elección responde a la rigidez/robustez del anclaje.

### Diapositiva 18 — Agujero de brida
- **E.** $A_{net}=(w-d)t$; $\sigma_{\max}=K_tV/A_{net}$; $\sigma_{apl}=V/(dt)$.
- **F.** A_net = 372 mm²; σmáx = 3.49 MPa; σapl = 5.22 MPa; **n_agujero = 60.23** ✅ (📄 factor) · 🧪 contraste FEM pendiente.

### Diapositiva 19 — Geometría de la soldadura
- **E.** $a=0.707h$; $r_e=r_i+a$.
- **F.** Tubo Ø100; h = 6 mm; a = 4.242 mm; re = 54.242 mm; As = 1389.2 mm²; Jp = 3.78×10⁶ mm⁴; Jx = Jp/2 (📄 propiedades).
- **I.** Corte del filete con garganta a, radios ri y re.

### Diapositiva 20 — Tensiones en soldadura
- **E.** $\tau=\frac{M_zr_e}{J_p}+\frac{F_h}{A_s}$; $\sigma=\frac{M_vr_e}{J_x}+\frac{F_z}{A_s}$; $\sigma'=\sqrt{\sigma^2+3\tau^2}$.
- **F.** τt = 3.235; τc = 0.269; τ = 3.504 MPa; σf = 2.112; σa = 0.113; σ = 2.226 MPa; σ' = 6.464 MPa; **n_ZAC = 32.49** (SAE 1020, 210 MPa); **n_aporte = 61.88** (E7018, 400 MPa) ✅.
- **G.** La ZAC (material base) gobierna.

## BLOQUE 3 — JUNTAS PRECARGADAS (GUÍA 3)

### Diapositiva 21 — Configuración D1/D2
- **C.** 6 × M10×1.5 laminados en frío; R_bc = 75 mm; placas SAE 1045; μ = 0.15; x = 0.3; Kf = 3; 100 °C; confiabilidad 99.9 %. D1: ISO 8765 12.9, L = 40 mm. D2: DIN 912 8.8, L = 30 mm.

### Diapositiva 22 — Carga externa y rigidez
- **E.** $W=\frac{2M_v}{NR_{bc}}$; $K_T=\frac{A_tE}{L}$; $K_P=\frac{K_{cono}}{2}$; $r=K_T/K_P$.
- **F.** W = 33.349 kgf; r_D1 = 0.1714; r_D2 = 0.2067.
- **H.** r pequeño ⇒ el tornillo absorbe sólo una fracción r/(1+r) de la carga externa (≈ 14.6 % D1, 17.1 % D2).

### Diapositiva 23 — Precarga y par de apriete
- **E.** $P_i=W(x+\frac{1}{1+r})$; $P_T=P_i+W\frac{r}{1+r}$; $M_{t(T)}=M_{t(AP)}+M_{t(C)}$.
- **F.** D1: Pi = 38.475 kgf, P_T = 43.354 kgf, Mt = 79.45 kgf·mm. D2: Pi = 37.641 kgf, P_T = 43.354 kgf, Mt = 77.73 kgf·mm.
- **I.** Diagrama de Rötscher (triángulos tornillo/pieza) + tabla.

### Diapositiva 24 — Estática y fatiga
- **E.** $\sigma_a=\frac{W_T}{2A_t}$; $\sigma_m=\frac{P_i+W_T/2}{A_t}$; $n_{est}=\frac{S_pA_t}{P_T}$; $n_{fat}=(\frac{\sigma_m}{\sigma_f}+\frac{K_f\sigma_a}{\sigma_e})^{-1}$.
- **F.** D1: n_est = 132.31; n_fat = 91.63. D2: n_est = 79.07; n_fat = 55.27. ✅ resistencia · ⚠️ definiciones σf, σe a revisar.

### Diapositiva 25 — Transmisión de par por fricción
- **E.** $M_{r(i)}=P_i\mu NR_{bc}$.
- **F.** Mr ≈ 2597 kgf·mm vs Mz = 22 981.17 kgf·mm → 11.3 %.
- **G.** ❌ **NO VERIFICA** al deslizamiento con la precarga teórica. Los tornillos operan a < 1.5 % de su carga de prueba ⇒ hay margen para aumentar la precarga (🔧 propuesta del borrador, no verificada).
- **H.** Un factor de seguridad resistente alto no garantiza que la unión transmita el par: la función real de la precarga es generar fricción.

## BLOQUE 4 — RODAMIENTOS (GUÍA 4)

### Diapositiva 26 — Montaje en O y reacciones
- **E.** $R_1=\frac{F_r(L_v+L_s)+M_f}{L_s}$; $R_2=R_1-F_r$ con Fr = Fh, Ka = Fz, Mf = Mv.
- **C.** Lv = 60 mm; Ls = 40 mm; n = 48.33 rpm; L10h ≥ 20 000 h.
- **F.** R1 = 2773.34 N; R2 = 2400.10 N.
- **H.** El voladizo (Lv > Ls) amplifica ≈ 7.4× la carga radial.

### Diapositiva 27 — FAG 32007X
- **E.** $F_{a(A)}=\frac{0.5F_{rB}}{Y_B}+K_a$; $L_{10h}=\frac{10^6}{60n}(\frac{C}{P})^k$.
- **F.** Fa(A) = 1066.55 N; Fa/Fr = 0.385 ≤ e → P = Fr = 2.773 kN; L10h = 4 160 089 h; FS_est = 21.09 ✅ (Y, e, C, C0 📄).

### Diapositiva 28 — FAG 7204B.TVP
- **E.** $W_s=2\sqrt2P_i$; $\delta_i=\frac{2\sqrt2P_i}{K_C}$.
- **F.** α = 40°; Pi = 110 N (Pi_mín = 88.45 N); Ws = 311.13 N > Ka = 157.43 N; δi = 10.37 µm; Fa(A) = 201.09 N; P = 2.773 kN; L10h = 38 896.29 h; FS_est = 2.76 ✅.

### Diapositiva 29 — Comparación y rodamiento solar 6206
- **F.** Tabla 32007X vs 7204B. 6206: dentado recto → Fa = 0; tres planetas a 120° → ΣFr = 0 idealizada; P → 0 ⚠️.
- **G.** ⚠️ El equilibrio global no demuestra que el 6206 no tenga carga (desalineación, errores de engrane, reparto desigual).

## BLOQUE 5 — TRANSMISIONES Y MOTORIZACIÓN (GUÍA 5)

### Diapositiva 30 — Configuración del planetario
- **E.** $Z_s=Z_c/K$; $Z_p=\frac{Z_c-Z_s}{2}$; coaxialidad $Z_s+2Z_p=Z_c$.
- **F.** Zc = 65; K = 5; Zs = 13; Zp = 26; m = 2 mm; e = 28 mm; Np = 3; Ø primitivos 26/52/130 mm.

### Diapositiva 31 — Relación y torques
- **E.** $i_t=\frac{Z_s}{Z_s+Z_c}=\frac16$; $I=\frac{d_s+d_p}{2}$; $M_{solar}=i_tM_{porta}$.
- **F.** i = 1/6 (6:1); I = 39 mm; M_porta = 225.45; M_solar = 37.57; M_corona = 187.87 N·m (balance: 37.57 + 187.87 = 225.44).

### Diapositiva 32 — Fuerzas en planetas y pernos
- **E.** $f_1=\frac{M_{solar}}{3R_{prim,s}}$; $f_3=2f_1$.
- **F.** f1 = 963.44 N; Fr1 = 350.66 N (📄, ángulo de presión no indicado en el mapa); f3 = 1926.88 N sobre el perno (soportado por INA NA 6902).

### Diapositiva 33 — Motor A1
- **E.** $M_{mot}=M_{solar}$; $\omega_{mot}=\omega_1/i_t$; $P=M\omega$.
- **F.** 37.57 N·m; 30.37 rad/s ≈ 290 rpm; 1141.08 W pico (ideal, sin pérdidas) ⚠️.

### Diapositiva 34 — Geometría transmisión A2
- **E.** $i=Z_m/Z_e$; $D=Z_ep/\pi$.
- **F.** Paso L, p = 9.525 mm, B = 25.4 mm; Zm = 15 (Ø45.48 mm); Ze = 30 (Ø90.96 mm); i = 0.50 (2:1).

### Diapositiva 35 — Inercia y fuerzas en A2
- **E.** $I_{A2}=\frac13m_2L_2^2+m_pL_2^2$; $M=I\alpha_f$; $F_t=M/R$; $V_t=\omega_2R$.
- **F.** I_A2 = 0.0797 + 0.3781 = 0.4578 kg·m²; M_A2 = 22.774 N·m; Ft = 500.77 N = 51.05 kgf; Vt = 0.250 m/s.

### Diapositiva 36 — Motor A2
- **F.** M_mot = 11.39 N·m; n_mot = 105 rpm; P = 125.21 W.
- **G.** ⚠️ Si φ1, φ2 son absolutas, ω_rel = ω2 − ω1 = 0.4363 rad/s ≈ 4.17 rpm (ilustración condicional del mapa, no recálculo).

### Diapositiva 37 — Comparación de motorizaciones
- Tabla A1 vs A2: planetario 6:1 vs correa 2:1; 37.57 vs 11.39 N·m; 290 vs 105 rpm; 1141.08 vs 125.21 W; ideal, sin η, sin ciclo térmico.

## BLOQUE 6 — ACTUADOR Z, RIGIDEZ Y MODAL (GUÍA 6) — 📄 resultados del borrador (el mapa termina en 6.1)

### Diapositiva 38 — Actuador Z Tipo C BSSP Overlap
- Husillo de bolas + guía estriada superpuestos (BSSP); motores A3/A4 dentro del eslabón 2 (reduce inercia en punta); transmisión por correa; vástago hueco para la línea neumática. Carrera general Z = 525 mm (especificación) vs carrera de trabajo z = 50 mm (selección) ⚠️ se conservan ambas sin unificarlas.

### Diapositiva 39 — Desacoplamiento A3/A4
- Camino 1: motor A3 → correa → tuerca del husillo → traslación Z. Camino 2: motor A4 → correa → tuerca estriada → rotación. Girar sólo la tuerca del husillo = Z; girar ambas sincronizadas = rotación pura.

### Diapositiva 40 — Modelo de rigidez
- θ2 = 0° (extendido), R_máx = 750 mm; árboles SAE 4140; eslabones de aluminio; a_z = 4.0 m/s²; frenado α_f. Puntos c (codo) y g (punta). Fuentes: torsión árbol A1, árbol A2, correa, flexión de eslabones.

### Diapositiva 41 — Giros por torsión
- **E.** $\theta_1=\frac{T_1L_{A1}}{GJ_{A1}}$; $\theta_{2,árbol}=\frac{T_2}{G}\sum\frac{l_i}{J_i}$ (del mapa).
- **F.** θ1 = 0.1659°; θ2_árbol = 0.0563°; θ2_correa = 0.4968° 📄; θ2_total = 0.5531°.

### Diapositiva 42 — Flechas en codo y punta
- c: δZ = 0.5414; δXY = 1.3922; δ = 1.4938 mm. g: δZ = 1.0257; δXY = 4.8623; δ = 4.9693 mm 📄.

### Diapositiva 43 — Diagnóstico
- Correa 49.0 %; árbol A1 44.6 % (93.6 % conjunto); eslabones 0.75 %; resto no desglosado en las fuentes (~5.65 %, no se grafica como dato).

### Diapositiva 44 — Optimizaciones
- 🔧 Correa HTD 5M / GT2-5M con alma de acero/Kevlar, objetivo θ2_correa < 0.18°. 🔧 Árbol A1 Ø35 → Ø45: rigidez ×2.73 (≈ (45/35)⁴ = 2.73, consistente con J ∝ d⁴).

### Diapositiva 45 — Frecuencias naturales
- Criterio f_n,1 ≥ 25–30 Hz. Rayleigh-Ritz: f_n,Z = 17.53 Hz ❌; Z estructural pura 28.4 Hz; f_n,XY = 20.86 Hz ❌; XY con A1 Ø45 = 34.47 Hz 🔧. 🧪 validación modal pendiente.

### Diapositiva 46 — Metodología CAD-FEM
- 8 pasos: CAD → materiales → condiciones de borde → cargas (Mz, Mv, Fh, Fz, a_z) → mallado → estático → modal → contraste. Autodesk Inventor Stress / Modal Analysis. 🧪 PENDIENTE.

## BLOQUE 7 — GRIPPER NEUMÁTICO FAIL-SAFE (GUÍA 7) — 📄

### Diapositiva 47 — Pieza y requisitos
- Cilindro de acero Ø87.5 mm, m = 3.0 kg, ρ = 7.83 g/cm³, h = 63.72 mm (h = 4m/(ρπD²)); agarre a h/3 = 21.24 mm.

### Diapositiva 48 — Mecanismo fail-safe
- Mordazas pivotantes + cono de enclavamiento β = 10°–12° + resorte ASTM A228 F ≈ 320–380 N. Sin presión: el resorte empuja el cono y bloquea las mordazas (cerrado). Con presión: el cilindro vence al resorte y abre.

### Diapositiva 49 — Verificación neumática
- FESTO AEVUZ-50-25-A-P-A, simple efecto a tracción; A_ef = 1850.40 mm²; F_apertura ≈ 600 N; ηc = 0.85; p_req = F/(ηc·A_ef) = 3.82 bar; p_línea = 6.0 bar; FS_p = 1.57 ✅.

## BLOQUE 8 — INTEGRACIÓN

### Diapositiva 50 — Cuadro maestro (ver Parte D)
### Diapositiva 51 — Limitaciones (ver Parte E)
### Diapositiva 52 — Conclusiones
- Se dimensionaron geometría, cargas, anclaje, soldadura, juntas, rodamientos, transmisiones, motores (ideal), actuador Z y gripper. Verifican resistencia de bulones, brida, soldadura, juntas, rodamientos y neumática. No verifican: fricción D1/D2 y criterio modal. Pendiente: convención A2, 6206, motores reales, CAD-FEM. El robot **no está validado en su conjunto**.

---

# PARTE D — Matriz general de resultados

| Etapa | Elemento | Criterio | Resultado | FS | Estado |
|---|---|---|---|---|---|
| 2 | Bulón M8 10.9 | Von Mises vs Sp | σVM = 27.18 MPa | 30.54 | ✅ |
| 2 | Agujero brida | Kt, aplastamiento | σ = 3.49 / 5.22 MPa | 60.23 | ✅ 🧪 |
| 2 | Soldadura ZAC | VM vs 210 MPa | σ' = 6.464 MPa | 32.49 | ✅ |
| 2 | Soldadura aporte | VM vs 400 MPa | σ' = 6.464 MPa | 61.88 | ✅ |
| 3 | D1 12.9 | estática / fatiga | — | 132.31 / 91.63 | ✅ ⚠️ |
| 3 | D2 8.8 | estática / fatiga | — | 79.07 / 55.27 | ✅ ⚠️ |
| 3 | D1/D2 | fricción Mr ≥ Mz | 2597 < 22 981 kgf·mm | 0.113 | ❌ 🔧 |
| 4 | FAG 32007X | L10h ≥ 20 000 h | 4 160 089 h | 21.09 | ✅ |
| 4 | FAG 7204B | L10h ≥ 20 000 h | 38 896.29 h | 2.76 | ✅ |
| 4 | FAG 6206 | P → 0 | hipótesis | — | ⚠️ |
| 5 | Motor A1 | ideal | 37.57 N·m · 1141 W | — | ⚠️ |
| 5 | Motor A2 | ideal | 11.39 N·m · 125 W | — | ⚠️ |
| 6 | Rigidez punta | — | 4.9693 mm | — | 📄 🔧 |
| 6 | Modal Z / XY | ≥ 25–30 Hz | 17.53 / 20.86 Hz | — | ❌ 🔧 🧪 |
| 7 | Neumática | p_req ≤ p_línea | 3.82 ≤ 6.0 bar | 1.57 | ✅ |

# PARTE E — Observaciones y limitaciones

1. **Convención angular A2** ⚠️ — φ2 absoluto en cinemática, ω2 usado como relativo en la correa. Condicional: ω_rel = 0.4363 rad/s (4.17 rpm).
2. **Dinámica simplificada** ⚠️ — masa rotante en A1, suma escalar de Fh; sin acoplamiento RR.
3. **Fricción D1/D2** ❌ — Mr ≈ 11.3 % de Mz. Propuesta: aumentar precarga (tornillos a < 1.5 % de su carga de prueba).
4. **Rodamiento 6206** ⚠️ — ΣFr = 0 global no implica P = 0 local.
5. **Motores** ⚠️ — valores ideales; faltan η, ciclo de trabajo, térmica, selección comercial.
6. **Rigidez y modal** ❌ — 17.53 y 20.86 Hz < 25 Hz; optimizaciones propuestas.
7. **Fuentes incompletas** 📄 — mapa termina en 6.1; θ2_correa, flechas, modal y Guía 7 son resultados reportados sin derivación documentada. Parámetros L_x, K_C, C, C0, Y, e, K_f, σf, σe no figuran con origen.
8. **Carrera Z** ⚠️ — 525 mm (especificación) vs 50 mm (selección del actuador).
9. **CAD-FEM** 🧪 — validación estática y modal pendiente.

# PARTE F — Especificación del PowerPoint (Plan de diagramación)

- **Formato:** 16:9 (13.333 × 7.5 in). Fondo blanco #FFFFFF; paneles gris claro #F3F5F8.
- **Colores con significado:** estructura azul oscuro #0F2740 / grafito #2B3440; magnitudes azul técnico #1F6FB2; solicitaciones críticas naranja #E8772E; verifica verde #2E9E5B; pendiente ámbar #E0A526; no verifica rojo discreto #C8423B.
- **Tipografía:** Segoe UI (Calibri como fallback). Títulos 28–30 pt bold; subtítulo/objetivo 16 pt; texto 14–16 pt; resultados 20–28 pt bold; tablas 12–14 pt; ecuaciones renderizadas como imagen (mathtext) a altura legible.
- **Jerarquía:** barra superior con número de bloque/guía y título; banda de objetivo; zona izquierda diagrama; zona derecha procedimiento (datos → ecuación → resultado → sello de estado); banda inferior "Interpretación física".
- **Estados:** sello redondeado con color del estado y texto (VERIFICA / NO VERIFICA / PENDIENTE / CAD-FEM / OPTIMIZACIÓN / REPORTADO).
- **Fuerzas:** flechas naranja; momentos: arco azul con punta; cotas: grafito finas con flechas dobles; CM: círculo cuarteado.
- **Tablas:** encabezado azul oscuro, texto blanco; filas alternadas gris muy claro; cifras alineadas a la derecha.
- **Diapositivas de sección:** fondo azul oscuro con número de bloque grande.
- **Notas del orador:** cargadas en cada diapositiva desde la sección J (y la trazabilidad K).

---

# ANEXO — Notas del orador completas (cargadas en el .pptx)

### Diapositiva 1 — Diseño y Verificación Mecánica de un Robot SCARA RRPR

**Notas del orador:** Presentamos el proceso completo de diseño del manipulador SCARA RRPR de 4 grados de libertad del Grupo A. El recorrido sigue las siete guías del proyecto: parámetros y cargas, anclajes y soldadura, juntas precargadas, rodamientos, transmisiones y motores, actuador Z con rigidez y análisis modal, y finalmente el gripper neumático fail-safe. En cada etapa vamos a mostrar datos, modelo, ecuaciones, resultados y estado real de la verificación, distinguiendo lo que verifica, lo que no verifica y lo que queda pendiente.

### Diapositiva 2 — Descripción del robot SCARA RRPR

**Interpretación física (visible):** SCARA = Selective Compliance Assembly Robot Arm: rígido en Z, compliante en XY. Con ejes verticales el peso no genera par en A1/A2, pero sí vuelco en la base y flexión en los eslabones.

**Notas del orador:** ¿Qué diseñamos? Un SCARA RRPR: dos rotaciones planas (A1 hombro y A2 codo), una prismática vertical (A3) y una rotación de muñeca (A4). La ventaja de esta arquitectura es la alta rigidez vertical para pick-and-place. Como los ejes A1, A2 y A4 son verticales, la gravedad no carga los motores rotativos, pero sí genera momento de vuelco y flexión, que verificamos más adelante. Esta descripción condiciona todas las etapas posteriores.

### Diapositiva 3 — Requisitos generales del Grupo A

**Interpretación física (visible):** El anillo 200–750 mm fija L1 y L2; las velocidades y la desaceleración de emergencia fijan las cargas dinámicas que dimensionan toda la estructura.

**Notas del orador:** Esta tabla es el origen de todos los números del proyecto. El alcance mínimo y máximo determinan las longitudes de los eslabones; las densidades lineales dan las masas; las velocidades y desaceleraciones dan pares e inercias. Si cambia algún dato de esta tabla, cambian en cascada todas las verificaciones de las guías siguientes.

### Diapositiva 4 — Mapa general de cálculos y dependencias

**Interpretación física (visible):** La Guía 1 es el nodo raíz: Mz, Mv, Fh y Fz alimentan anclajes, juntas, rodamientos y planetario. La cinemática alimenta la correa A2 y la rigidez; el gripper usa la masa de la pieza.

**Notas del orador:** Este mapa reproduce el diagrama de dependencias del mapa de cálculos, extendido con las etapas 6 y 7. La idea central es la trazabilidad: cada verificación consume resultados de una etapa anterior. Por eso un error en la pose crítica o en la inercia se propaga a bulones, soldadura, juntas y rodamientos. Durante la exposición vamos a indicar en cada diapositiva de dónde vienen los datos y a qué cálculo alimentan.

### Diapositiva 5 — Metodología de dimensionamiento

**Interpretación física (visible):** El proceso no es lineal: dos verificaciones no se cumplen (fricción en D1/D2 y criterio modal) y obligan a volver al dimensionamiento; la validación CAD-FEM queda pendiente.

**Notas del orador:** Seguimos el ciclo requisitos, modelo, cargas, selección, dimensionamiento, verificación, optimización y validación. Lo importante es que el proyecto muestra lazos reales de retorno: la junta precargada no transmite el par de frenado por fricción y las frecuencias naturales estimadas quedan por debajo de 25–30 Hz. Ambas situaciones llevan a propuestas de rediseño que todavía deben confirmarse.

### Diapositiva 6 — Parámetros iniciales y geometría

**Interpretación física (visible):** Extendido el brazo alcanza L1 + L2; plegado alcanza |L1 − L2|. Con estas dos condiciones se obtienen las longitudes sin iterar.

**Notas del orador:** Planteamos el brazo como un mecanismo planar RR. El alcance máximo se da con el brazo extendido y el mínimo con el brazo plegado. Estas dos ecuaciones son suficientes para despejar L1 y L2. Los valores a1 y a2 se conservan como dimensiones reportadas del borrador. Esto alimenta el dimensionamiento de eslabones de la diapositiva siguiente.

### Diapositiva 7 — Dimensionamiento de eslabones

**Interpretación física (visible):** El eslabón 1 es más largo y pesado, pero la inercia total la domina la masa en punta: aligerar actuador Z + gripper es la palanca más eficaz.

**Notas del orador:** Despejamos L1 y L2 del sistema de alcances: 475 y 275 mm. Las masas salen de multiplicar la densidad lineal por la longitud, y suponiendo distribución uniforme el centro de masa del eslabón 1 está a la mitad, 237.5 mm. Estos valores pasan a la cinemática, a la dinámica y a la transmisión del eje A2.

### Diapositiva 8 — Modelo cinemático del manipulador

**Interpretación física (visible):** La convención absoluta reproduce las coordenadas reportadas, pero condiciona la velocidad relativa de A2 usada luego en la transmisión por correa.

**Notas del orador:** Colocamos el origen en A1 y medimos ambos ángulos desde el eje X fijo, es decir como orientaciones absolutas; así se reproducen exactamente las coordenadas del borrador. En la notación típica de robots RR el segundo ángulo es relativo, y entonces habría que usar φ1 más φ2. Dejamos explícita esta diferencia porque impacta en la velocidad de la articulación A2 y en el motor A2.

### Diapositiva 9 — Configuración crítica analizada

**Interpretación física (visible):** dp ≈ 0.99·R_máx: la pose casi extendida maximiza los brazos de palanca respecto de A1 y, por lo tanto, inercia, vuelco y par de frenado.

**Notas del orador:** Con los ángulos 80 y 97.5 grados calculamos el codo, el centro de masa del eslabón 2 y la punta. Los radios d2 y dp son las distancias a A1 que usaremos en Steiner y en los momentos. Elegimos esta pose porque la punta queda prácticamente en el alcance máximo, que es donde las cargas sobre la base son mayores.

### Diapositiva 10 — Velocidades angulares y frenado de emergencia

**Interpretación física (visible):** El frenado de emergencia triplica todas las cargas inerciales; por eso las verificaciones de base, juntas y transmisiones se hacen con α_f.

**Notas del orador:** Pasamos las velocidades de grados por segundo a radianes por segundo y a rpm, que se usan en motores y rodamientos. La desaceleración de emergencia se adopta como tres veces la normal. Como el par inercial es proporcional a la aceleración angular, este caso es el que dimensiona. El valor de ω2 se conserva como reportado, sujeto a la revisión de convención angular.

### Diapositiva 11 — Momento de inercia respecto de A1 (Steiner)

**Interpretación física (visible):** La carga en punta aporta ≈ 61 % de la inercia total: por su distancia al eje, cada kilogramo en el extremo pesa mucho más que en el eslabón 1.

**Notas del orador:** Aplicamos Steiner: inercia propia de barra delgada respecto de su centro más masa por distancia al cuadrado hasta A1. La carga en punta se trata como masa puntual. El total de 4.53 kilogramo metro cuadrado es el que multiplica a la desaceleración para obtener el par de frenado en la siguiente diapositiva.

### Diapositiva 12 — Par de frenado y fuerzas inerciales

**Interpretación física (visible):** Mz es la solicitación dominante del proyecto. El modelo trata el conjunto como masa rotante en A1 y suma módulos de Fh: es conservador, pero no reemplaza la dinámica acoplada RR.

**Notas del orador:** El par de frenado se obtiene como inercia por desaceleración: 75 N·m en frenado normal y 225 N·m en emergencia. La fuerza horizontal es la suma de las fuerzas tangenciales de cada masa; se suman módulos, lo que es conservador. La fuerza centrípeta de la punta es menor. Aclaramos que es un modelo simplificado que no incluye el acoplamiento entre articulaciones de un robot RR.

### Diapositiva 13 — Cargas gravitatorias y momento de vuelco

**Interpretación física (visible):** El peso es moderado, pero al actuar en voladizo genera un momento de vuelco que tracciona una fila de bulones y flexiona la columna.

**Notas del orador:** Sumamos los pesos para la carga axial y los pesos por su brazo de palanca para el momento de vuelco. Los brazos son los mismos radios d1, d2 y dp de la pose crítica. El vuelco de 73.6 N·m es menor que el par de frenado, pero define la tracción en bulones, la flexión en la soldadura y la carga externa en las juntas precargadas.

### Diapositiva 14 — Resultante de solicitaciones en la base

**Interpretación física (visible):** Mz ≈ 3·Mv: el par torsor de frenado gobierna bulones, juntas precargadas y planetario; Mv y Fz gobiernan tracción y flexión.

**Notas del orador:** Este es el diagrama de cuerpo libre que entregamos a las etapas siguientes. Conservamos las unidades SI y las equivalencias en kgf y kgf·mm porque la guía de juntas trabaja en esas unidades. A partir de acá cada verificación toma este juego de cargas.

### Diapositiva 15 — Geometría del anclaje: base, brida y bulones

**Interpretación física (visible):** El bulón de esquina, el más alejado del centro, recibe el mayor corte por torsión: es el bulón crítico a verificar.

**Notas del orador:** La base sigue la referencia comercial Epson LS3-B/LS6-B con seis bulones M8 clase 10.9. Para el corte por torsión importan la distancia del bulón más alejado y la suma de distancias al cuadrado; el dibujo se armó de forma compatible con esos dos valores. Bajo vuelco, la hipótesis es que una fila de tres bulones toma la tracción.

### Diapositiva 16 — Distribución de esfuerzos en los bulones

**Interpretación física (visible):** El corte por torsión es proporcional a la distancia al centro; sumarlo escalarmente con el corte directo es conservador porque supone que ambos se alinean.

**Notas del orador:** Primero repartimos Mz como corte proporcional a la distancia: el bulón de esquina toma 501.7 N. El corte directo de Fh se reparte por igual entre seis bulones, 62.2 N. Se suman en forma escalar, conservadora. La tracción por vuelco se calcula con tres bulones y el brazo L_x; ese brazo no figura explícitamente en el mapa, por eso el valor se conserva como reportado.

### Diapositiva 17 — Verificación resistente del bulón M8 (Von Mises)

**Interpretación física (visible):** La reserva es muy alta: el M8 10.9 está sobredimensionado para la carga y su elección responde a robustez y rigidez del anclaje.

**Notas del orador:** Con la sección resistente de 36.6 mm² obtenemos la tensión normal por tracción y la cortante por corte. Las combinamos con Von Mises, que pondera el corte por raíz de tres. La tensión equivalente de 27 MPa frente a 830 MPa de resistencia de prueba da un factor de 30.5. El bulón verifica con amplio margen.

### Diapositiva 18 — Verificación del agujero de la brida

**Interpretación física (visible):** La brida de 12 mm en SAE 1020 trabaja muy por debajo de su límite; el detalle de concentración debería contrastarse con el FEM de la base.

**Notas del orador:** En la brida verificamos dos mecanismos: tracción en la sección neta, amplificada por el factor de concentración 2.3, y aplastamiento del agujero contra el bulón. Ambas tensiones son de pocos MPa frente a 210 MPa del SAE 1020. El factor 60 se conserva como reportado; el contraste con simulación queda pendiente.

### Diapositiva 19 — Geometría de la soldadura columna–base

**Interpretación física (visible):** La garganta del filete se trata como un anillo delgado: su momento polar resiste el par Mz y su momento axial resiste el vuelco Mv.

**Notas del orador:** La columna tubular de 100 mm se suelda a la base con un filete perimetral de 6 mm. La garganta efectiva es 0.707 por el cateto. Tratamos la soldadura como un anillo con radio exterior 54.24 mm; el área y el momento polar se conservan como reportados, y el momento axial es la mitad del polar por simetría.

### Diapositiva 20 — Tensiones y verificación de la soldadura

**Interpretación física (visible):** La zona afectada por el calor del SAE 1020 es la más débil; aun así la reserva supera 30. La evaluación real depende además de dirección de tensiones, norma y calidad de ejecución.

**Notas del orador:** El par torsor y la fuerza horizontal generan corte en la garganta; el vuelco y la carga axial generan tensión normal. Las combinamos con Von Mises y comparamos con el material base, que gobierna, y con el material de aporte E7018. Ambos factores son altos. Señalamos que la verificación de soldaduras real también depende del criterio normativo y de la ejecución.

### Diapositiva 21 — Configuración de las juntas precargadas D1 y D2

**Interpretación física (visible):** Las dos juntas comparten carga y geometría; difieren en clase del tornillo y longitud de agarre, lo que cambia la relación de rigideces y la reserva resistente.

**Notas del orador:** Analizamos dos juntas bridadas con seis tornillos M10 en un círculo de 75 mm. D1 usa tornillos 12.9 con 40 mm de agarre; D2 usa 8.8 con 30 mm. Las condiciones de servicio, temperatura de 100 grados y confiabilidad 99.9 por ciento, afectan la resistencia a fatiga. El coeficiente de fricción 0.15 será clave para la transmisión de par.

### Diapositiva 22 — Carga externa por tornillo y rigidez de la junta

**Interpretación física (visible):** Con r pequeño el tornillo absorbe sólo r/(1+r) de la carga externa (≈ 14.6 % en D1 y 17.1 % en D2); el resto descomprime las placas.

**Notas del orador:** La carga externa por tornillo surge de repartir el momento de vuelco en el círculo de bulones. Luego modelamos tornillo y placas como resortes: la rigidez del tornillo es área por módulo sobre longitud y la de placas se obtiene con el cono de compresión. La relación r define qué fracción de la carga externa llega al tornillo. D2, más corta, tiene un tornillo relativamente más rígido.

### Diapositiva 23 — Precarga y par de apriete

**Interpretación física (visible):** La precarga se elige para que, aplicada W, quede una compresión remanente; ambas juntas llegan a la misma fuerza total en el tornillo.

**Notas del orador:** En el diagrama de Rötscher la recta del tornillo y la de las placas se cruzan en la precarga. Al aplicar W, el tornillo se carga un poco más y las placas se descomprimen. Con la reserva x de 0.3 calculamos la precarga y la fuerza total en el tornillo, 43.35 kgf en ambos casos. El par de apriete suma el par en la rosca y en la cabeza.

### Diapositiva 24 — Verificación estática y a fatiga de los tornillos

**Interpretación física (visible):** Los tornillos trabajan a una fracción mínima de su capacidad. Pero resistencia no es lo mismo que función: falta verificar si la junta transmite el par.

**Notas del orador:** La carga alternante es la mitad del incremento que recibe el tornillo, y la media incluye la precarga. Con estos valores la seguridad estática y a fatiga es muy alta en ambas juntas. Mantenemos la fórmula de fatiga tal como fue adoptada, con la observación de que deben revisarse las definiciones de los límites usados. Ahora viene el punto crítico: la fricción.

### Diapositiva 25 — Transmisión de par por fricción entre bridas

**Interpretación física (visible):** La función real de la precarga es generar fricción. Con la precarga teórica la junta desliza: hay que aumentar la precarga o rediseñar la unión y volver a verificar todo el conjunto (propuesta, no verificada).

**Notas del orador:** Esta es la diapositiva más importante del bloque. La junta transmite el par por fricción entre bridas: la capacidad es precarga por coeficiente de fricción por número de tornillos por radio. Da unos 2600 kgf·mm contra casi 23 000 de demanda: sólo el 11 por ciento. Los factores de seguridad altos de la diapositiva anterior no resuelven esto. Como los tornillos trabajan a menos del 1.5 por ciento de su carga de prueba, el borrador propone aumentar la precarga, pero esa verificación todavía no está hecha.

### Diapositiva 26 — Montaje en «O» del eje A1 y reacciones

**Interpretación física (visible):** Con voladizo mayor que la separación entre apoyos, la carga radial se amplifica ≈ 7.4 veces: las reacciones, no la carga externa, dimensionan los rodamientos.

**Notas del orador:** Modelamos el eje A1 como viga con dos apoyos y voladizo. Tomamos momentos respecto del apoyo B para obtener R1, y por suma de fuerzas R2. El momento de vuelco se suma como momento externo. El resultado muestra que la separación corta entre apoyos multiplica la carga: por eso conviene el montaje en O, que aumenta la distancia efectiva entre centros de presión.

### Diapositiva 27 — Alternativa 1 · Rodamientos de rodillos cónicos FAG 32007X

**Interpretación física (visible):** La geometría cónica induce carga axial, pero la capacidad de rodillos es muy alta: la vida supera holgadamente el objetivo. Y, e, C y C0 se toman del catálogo citado en la fuente.

**Notas del orador:** En los cónicos la carga radial induce una componente axial por la geometría del contacto. Con la condición de cargas de la fuente, el rodamiento A toma 1066 N axiales. Como la relación axial/radial es menor que e, la carga equivalente es la radial. La vida nominal resulta de millones de horas y la seguridad estática de 21: verifica con mucha reserva.

### Diapositiva 28 — Alternativa 2 · Contacto angular FAG 7204B.TVP con precarga

**Interpretación física (visible):** La precarga elimina juego y rigidiza el eje; su vida es menor que la del cónico pero cumple el objetivo con margen ≈ 1.9.

**Notas del orador:** Con contacto angular de 40 grados aplicamos una precarga de 110 N, mayor que la mínima de 88 N. La carga de separación de 311 N supera la axial externa, así que los rodamientos no se descargan. La deformación inicial es de 10 micrones. La vida de casi 39 000 horas supera las 20 000 requeridas y la seguridad estática es 2.76.

### Diapositiva 29 — Comparación de alternativas y rodamiento del solar FAG 6206

**Interpretación física (visible):** Ambas soluciones cumplen la vida objetivo. Para el 6206, la simetría ideal cancela fuerzas en conjunto, pero desalineaciones, errores de engrane o reparto desigual pueden cargarlo: debe verificarse.

**Notas del orador:** Las dos alternativas del eje A1 cumplen; el cónico con enorme reserva, el angular con precarga y mayor rigidez. Para el rodamiento del solar la fuente supone que las tres fuerzas radiales de los planetas se cancelan y entonces la carga tiende a cero. Señalamos que eso no se deduce sólo del equilibrio global: un rodamiento particular puede tener carga por desalineación o reparto desigual, así que queda pendiente de revisión.

### Diapositiva 30 — Configuración del tren planetario del eje A1

**Interpretación física (visible):** Corona fija, solar de entrada y portaplanetas de salida. La coaxialidad asegura que solar, planetas y corona engranen en un mismo eje.

**Notas del orador:** Partimos de la corona de 65 dientes y la relación de diseño 5 para el solar, que da 13 dientes; los planetas salen de la condición de coaxialidad, 26 dientes. Con módulo 2 los diámetros primitivos son 26, 52 y 130 mm. El modelo 3D con perfil de evolvente se generó en Autodesk Inventor; el render muestra el planetario en corte.

### Diapositiva 31 — Relación de transmisión y torques del planetario

**Interpretación física (visible):** La corona fija toma la mayor parte del par como reacción; el motor sólo debe aportar un sexto del par de salida.

**Notas del orador:** Con corona fija, entrada por el solar y salida por el portaplanetas, la relación es Zs sobre Zs más Zc: un sexto. El portaplanetas debe entregar el par de frenado Mz. Despreciando pérdidas, el solar recibe un sexto y la corona reacciona con el resto; la suma cierra el balance. Estos pares pasan al cálculo de fuerzas en dientes y pernos.

### Diapositiva 32 — Fuerzas en planetas y pernos

**Interpretación física (visible):** Cada planeta recibe f1 del solar y f1 de la corona en el mismo sentido: el perno soporta el doble y lo transmite al portaplanetas.

**Notas del orador:** Repartimos el par del solar entre tres planetas sobre su radio primitivo: 963 N tangenciales. En un planeta en equilibrio, las fuerzas del solar y de la corona son iguales y del mismo sentido, por lo que el perno recibe el doble, 1927 N. La componente radial se conserva como reportada. Los rodamientos de agujas INA NA 6902 soportan esa carga en cada planeta.

### Diapositiva 33 — Requerimiento ideal del motor A1

**Interpretación física (visible):** Es el punto de operación mecánico ideal en frenado de emergencia. No constituye la selección comercial del motor.

**Notas del orador:** El motor ve el par del solar y gira seis veces más rápido que A1: 290 rpm. La potencia pico ideal resulta de 1141 W. Aclaramos que es un valor sin pérdidas; para seleccionar el motor real hay que incorporar rendimiento del planetario, ciclo de trabajo, margen de sobrecarga y comportamiento térmico.

### Diapositiva 34 — Geometría de la transmisión por correa del eje A2

**Interpretación física (visible):** La correa dentada transmite sin deslizamiento y permite alejar el motor del codo; la reducción 2:1 duplica el par disponible.

**Notas del orador:** Para el codo usamos una correa síncrona de paso L. La polea motriz de 15 dientes y la conducida de 30 dan relación 2 a 1. Los diámetros primitivos salen de dientes por paso sobre pi. La geometría se validó en Autodesk Inventor. Esta correa luego aparece como la principal fuente de flexibilidad del brazo.

### Diapositiva 35 — Inercia y fuerzas en el eje A2

**Interpretación física (visible):** La punta aporta ≈ 83 % de la inercia del codo. La fuerza útil de 500 N en la correa define su tensión y su deformación.

**Notas del orador:** Respecto del codo, el eslabón 2 se trata como barra que gira por un extremo, un tercio de m L cuadrado, más la masa de punta. Con la desaceleración de emergencia el par es 22.8 N·m, y dividido por el radio de la polea conducida da 500 N en la correa. La velocidad tangencial es baja. Queda pendiente confirmar que ω2 sea la velocidad relativa de la articulación.

### Diapositiva 36 — Requerimiento ideal del motor A2

**Interpretación física (visible):** Con la convención absoluta de la cinemática, la velocidad relativa del codo sería mucho menor que 52.5 rpm: debe definirse una sola convención antes de seleccionar el motor.

**Notas del orador:** El par del motor es la mitad del par del codo, y su velocidad el doble: 11.4 N·m y 105 rpm, con potencia de 125 W. Señalamos una inconsistencia del modelo: si los ángulos de la cinemática son absolutos, la velocidad relativa del codo sería ω2 menos ω1, unos 4 rpm. Es una ilustración condicional, no un recálculo; la convención debe resolverse antes de cerrar la selección.

### Diapositiva 37 — Comparación de las motorizaciones A1 y A2

**Interpretación física (visible):** A1 mueve todo el brazo y requiere casi 10 veces la potencia de A2. Ambos valores son ideales y no constituyen todavía una selección comercial.

**Notas del orador:** El motor A1 domina la demanda porque acelera y frena todo el brazo con la carga; A2 sólo mueve el eslabón 2 y la punta. Las relaciones de reducción se eligieron para llevar las velocidades a rangos de servomotor. Insistimos en que los valores son de modelo ideal, sin pérdidas ni ciclo térmico.

### Diapositiva 38 — Selección del actuador Z · Tipo C BSSP Overlap

**Interpretación física (visible):** Ubicar los motores en el eslabón 2 reduce la masa móvil en la punta, que es la que más pesa en la inercia. El vástago hueco lleva el aire al gripper sin mangueras externas.

**Notas del orador:** Elegimos el actuador tipo C, un husillo de bolas con guía estriada superpuestos, que en un solo vástago permite subir y bajar y además girar. Los motores quedan en el eslabón 2, no en la punta, lo que reduce inercia. El vástago hueco permite llevar la neumática del gripper por dentro. Conservamos la distinción entre la carrera general de 525 mm de los requisitos y la carrera de trabajo de 50 mm usada en la selección.

### Diapositiva 39 — Desacoplamiento de movimientos A3 / A4

**Interpretación física (visible):** Las dos tuercas trabajan sobre el mismo vástago: la combinación de sus giros define si el vástago sube, gira o hace ambas cosas.

**Notas del orador:** El vástago tiene rosca de husillo y estrías. Si gira sólo la tuerca del husillo, el vástago sube o baja sin girar porque la estría lo retiene. Si giran ambas tuercas a la misma velocidad, el vástago gira sin avanzar. Combinando velocidades se obtiene cualquier movimiento helicoidal. Así se desacoplan A3 y A4 con motores fijos al eslabón.

### Diapositiva 40 — Modelo de rigidez del manipulador

**Interpretación física (visible):** La configuración extendida maximiza los brazos de palanca, por lo que es el peor caso para la deformación en la punta.

**Notas del orador:** Para rigidez evaluamos el brazo extendido, que es el caso de mayor voladizo. Cargamos con peso más aceleración vertical y con el frenado de emergencia. Medimos desplazamientos en el codo y en la punta, sumando las contribuciones de los árboles, la correa y los eslabones. A partir de acá los resultados provienen del borrador, porque el mapa de cálculos se interrumpe en la etapa 6.1.

### Diapositiva 41 — Giros por torsión de árboles y correa

**Interpretación física (visible):** La correa gira casi 9 veces más que el árbol A2: la transmisión flexible domina el giro del codo.

**Notas del orador:** El giro por torsión de un árbol es par por longitud sobre módulo de corte por momento polar; para un árbol escalonado se suman tramos. El árbol A1 gira 0.17 grados y el A2 sólo 0.06. La correa, en cambio, aporta 0.5 grados; este valor se conserva como reportado porque su desarrollo no figura en el mapa.

### Diapositiva 42 — Flechas en el codo y en la punta

**Interpretación física (visible):** En la punta el desplazamiento en el plano es ≈ 5 veces el vertical: el brazo es más flexible en XY, coherente con la arquitectura SCARA y los giros acumulados.

**Notas del orador:** Los giros angulares en A1 y A2 se convierten en desplazamientos multiplicados por el brazo de palanca, por eso crecen hacia la punta. En la punta el desplazamiento total es casi 5 mm, dominado por el plano XY. El desplazamiento vertical es del orden de 1 mm. Esto anticipa que la rigidez torsional es el punto débil del diseño.

### Diapositiva 43 — Diagnóstico de flexibilidad

**Interpretación física (visible):** Los eslabones casi no influyen: rigidizarlos no mejoraría la precisión. Hay que actuar sobre la correa y el árbol A1.

**Notas del orador:** El diagnóstico muestra que la correa y el árbol A1 explican el 93.6 por ciento de la deformación plana; los eslabones de aluminio menos del 1 por ciento. Esta es la información clave para optimizar: no tiene sentido agregar material a los eslabones, sino cambiar la correa y engrosar el árbol.

### Diapositiva 44 — Propuestas de optimización de rigidez

**Interpretación física (visible):** Ambas intervenciones atacan el 93.6 % de la flexibilidad. Su efecto final debe confirmarse con el recálculo y el análisis modal.

**Notas del orador:** La primera propuesta reemplaza la correa paso L por un perfil HTD o GT2 de 5 mm con alma de acero o Kevlar, buscando bajar el giro de la correa por debajo de 0.18 grados. La segunda engrosa el árbol A1 de 35 a 45 mm; como la rigidez torsional crece con la cuarta potencia del diámetro, se multiplica por 2.73. Son propuestas: su desempeño todavía debe confirmarse.

### Diapositiva 45 — Frecuencias naturales estimadas

**Interpretación física (visible):** Las frecuencias bajas implican riesgo de resonancia con la dinámica del servo. La mejora del árbol A1 llevaría XY sobre la banda, pendiente de validar en Inventor Modal Analysis.

**Notas del orador:** Estimamos las frecuencias con Rayleigh-Ritz. En el diseño inicial, tanto el modo vertical como el plano quedan por debajo de 25 Hz. La estructura pura en Z daría 28 Hz, lo que indica que la flexibilidad está en las transmisiones. Con el árbol A1 de 45 mm el modo XY subiría a 34.5 Hz. Ninguno de estos valores reemplaza la validación modal por elementos finitos.

### Diapositiva 46 — Metodología de validación CAD-FEM (ítems F y G)

**Interpretación física (visible):** La validación numérica es el paso que cierra el ciclo de diseño: confirma concentraciones de tensión, rigidez global y frecuencias propias.

**Notas del orador:** Planteamos los ocho pasos: preparar el CAD, asignar materiales, definir condiciones de borde en la base, aplicar las cargas de la Guía 1, mallar, resolver el caso estático y el modal, y contrastar con los valores analíticos. No presentamos resultados porque la simulación todavía no se realizó; es la principal validación pendiente.

### Diapositiva 47 — Pieza a manipular y requisitos de agarre

**Interpretación física (visible):** La pieza es compacta y pesada: el gripper debe garantizar sujeción aun ante pérdida de presión, porque su caída sería peligrosa.

**Notas del orador:** La pieza es un cilindro de acero de 3 kg y 87.5 mm de diámetro. Con la densidad despejamos la altura, 63.7 mm, y la zona de agarre se fija a un tercio de la altura. El render muestra el gripper sujetando la pieza del Grupo A. El requisito funcional central es la sujeción segura ante fallas.

### Diapositiva 48 — Mecanismo de sujeción fail-safe

**Interpretación física (visible):** Sin presión el resorte empuja el cono y bloquea las mordazas; el ángulo pequeño del cono multiplica la fuerza de cierre y evita que la pieza abra las mordazas.

**Notas del orador:** El gripper es normalmente cerrado. El resorte empuja un cono de 10 a 12 grados entre las mordazas pivotantes; por ser un ángulo pequeño, el cono actúa como cuña y multiplica la fuerza de cierre. Para abrir hay que aplicar presión al cilindro, que vence al resorte. Si se corta el aire, el gripper queda cerrado: esa es la condición fail-safe.

### Diapositiva 49 — Selección y verificación neumática

**Interpretación física (visible):** Con 6 bar de línea sobra margen para vencer al resorte; el margen de 1.57 cubre variaciones de presión y rozamientos del mecanismo.

**Notas del orador:** Elegimos un cilindro compacto FESTO de simple efecto. La fuerza de apertura debe vencer al resorte y al rozamiento, unos 600 N. Dividiendo por el área efectiva y la eficiencia obtenemos 3.82 bar necesarios. La red de 6 bar da un factor de seguridad de 1.57. Verifica en el cálculo reportado.

### Diapositiva 50 — Cuadro maestro de verificaciones

**Notas del orador:** Este cuadro resume el estado del proyecto. Verifican con amplio margen la resistencia de bulones, brida, soldadura, tornillos de las juntas, rodamientos y la neumática. No verifican la transmisión de par por fricción de las juntas y el criterio modal del diseño inicial. Quedan pendientes la hipótesis del rodamiento solar, la selección real de motores y toda la validación CAD-FEM. Un mismo componente puede verificar resistencia y no verificar función, como las juntas precargadas.

### Diapositiva 51 — Limitaciones y puntos abiertos

**Notas del orador:** No todos los puntos abiertos son fallas. Separamos incertidumbres, como la convención angular o la carrera Z; limitaciones del modelo, como la dinámica simplificada o los motores ideales; e incumplimientos calculados, que son la fricción de las juntas y el criterio modal. Para cada uno indicamos qué consecuencia tiene para el diseño y qué acción corresponde.

### Diapositiva 52 — Conclusiones generales

**Interpretación física (visible):** El robot está dimensionado y la mayoría de sus componentes verifican resistencia, pero el conjunto NO está validado: faltan resolver la fricción en juntas, la rigidez/modal y la simulación CAD-FEM.

**Notas del orador:** Para cerrar: dimensionamos el robot completo desde los requisitos y verificamos la resistencia de casi todos sus elementos con márgenes amplios. Pero también encontramos dos incumplimientos reales, la fricción de las juntas y las frecuencias naturales, y varias hipótesis que hay que revisar. Por eso no afirmamos que el robot esté validado: proponemos optimizaciones concretas y la validación CAD-FEM como siguiente paso.
