# FEM nativo en Análisis de tensión de Inventor 2027.2 (01/12/2026)

Tres estudios estáticos lineales, resueltos en Inventor y guardados en los `.ipt`. Cargas de `calculo/resultados.json`, caso `base` (masa constructiva del efector). E = 191 230 MPa, ν = 0,29 (cátedra).

> **Vigente (19:24):** $F_R$ aplicada en el eje del brazo, 59 mm sobre D2. El Anexo E.1 se genera con los resultados de esta tabla. Las secciones 1 a 4 conservan el historial de la corrida anterior (fuerza en D2).

| Vigente | Valor |
|---|---|
| Momento aplicado en la cara D2 (FEM_01) | (−134,55; −21,61; 368,15) N·m |
| Reacción en la base del cordón | (523,4; −558,2; 195,9) N y (276,9; 155,1; −368,2) N·m, igual al cálculo |
| Convergencia en la garganta (2 / 1 / 0,8 mm) | 3,19 / 3,19 / 3,22 MPa; pico 17,6 / 21,3 / 30,2 (singular) |
| Garganta: FEM integración / fuerzas nodales | 3,22 / 3,39 MPa |
| Cálculo: línea media / fibra externa / informe | 3,23 / 3,29 / 3,52 MPa |
| Desviación contra el informe | −8,8 % a −3,8 % |
| Momento en el pie (FEM_02, precarga) | (−261,26; −140,43; 368,15) N·m |
| Fuerza por arandela a 1000 kgf, 1 a 6 | 9850,60; 9752,62; 9704,74; 9754,84; 9852,82; 9900,70 N |
| Reacción nativa a 1000 kgf | (523,4; −558,2; 59 010) N y (243,6; 136,4; −368,1) N·m, a la precisión del cuadro de Inventor |
| Base con tendencia a abrir a 1000 kgf | 17,53 %. Percentil 99,9 de tracción normal: 0,425 MPa |
| Normal integrada en radio de 24 mm por perno | 7611 a 7982 N |
| Corte integrado en radio de 24 mm por perno | 525 a 683 N |

Inventor terminó «Agujeros D1 precarga» a las 19:24:15 y guardó la pieza a las 19:24:25. Se conservaron 220 207 nodos y 138 934 elementos. La superposición de tensiones a 1000 kgf daba 17,43 % y 0,424 MPa. La diferencia máxima en normales y cortes de la tabla por perno fue 1,65 %. El JSON de superposición arrastra el desplazamiento de la corrida de 500 kgf porque sólo sustituye las tensiones. El desplazamiento máximo nativo a 1000 kgf fue 0,0027 mm. Las sensibilidades de 700 y 1300 kgf siguen calculadas por superposición.

El apoyo adherido permite ubicar las regiones con tendencia a abrirse. La separación efectiva requiere un estudio de contacto con los pernos y la fundación.

`Respaldo_malla08/` es una copia del FEM_01 con la malla de 0,8 mm ya resuelta.

## 1. Cordón tubo–brida (`FEM_01_Cordon_tubo_brida.ipt`)

- **Modelo:** brida D1, tubo Ø203/183, filetes de 6 mm y brida D2 en una pieza. Holgura de 0,2 mm bajo el tubo: la carga sólo pasa por el filete. SAE 1020.
- **Cargas en la cara superior (z = 270 mm):** F = (−523,41; 558,21; −195,87) N y M = (−101,62; 9,27; 368,15) N·m.
- **Apoyo:** cara inferior de la brida fija.
- **Malla:** tetraedros cuadráticos, factor 1,5, control local en el filete y en la cara oculta de la raíz.

### Control de equilibrio (reacción nativa de Inventor en z = 15 mm)

| | Fx | Fy | Fz | Mx | My | Mz |
|---|---|---|---|---|---|---|
| Inventor (N, N·m) | 523,4 | −558,2 | 195,9 | 244,0 | 124,2 | −368,2 |
| A mano, cambiado de signo | 523,41 | −558,21 | 195,87 | 243,96 | 124,20 | −368,15 |

El vuelco de F_R y el del peso **se suman**. Esta reacción se leyó en la primera corrida (E = 220 GPa, material original): no depende de E.

### Convergencia en la garganta

Tensión media en la garganta, √(σz² + 3τ²), máxima sobre el contorno.

| Malla local | Nodos | Elementos | FEM, integración [MPa] | Pico de Von Mises [MPa] |
|---|---|---|---|---|
| 2 mm | 188 270 | 122 200 | 2,97 | 16,0 |
| 1 mm | 321 143 | 214 119 | 3,05 | 19,5 |
| 0,8 mm + raíz refinada | 946 487 | 648 991 | **3,07** | 27,0 |

El pico crece al refinar (16 → 27 MPa): es la **singularidad de la raíz** y no se usa. La media cambia 0,8 % entre las dos últimas mallas.

### Comparación (malla de 0,8 mm)

| | MPa | FEM por integración (3,07) | FEM por fuerzas nodales (3,21) |
|---|---|---|---|
| Cálculo, línea media de la garganta | 3,06 | +0,3 % | +4,8 % |
| Cálculo, fibra externa | 3,12 | −1,3 % | +2,9 % |
| Informe, σ_VM con los máximos sumados | 3,34 | **−7,9 %** | **−4,0 %** |

En el **tubo**, a media altura: FEM 1,615 MPa, cálculo 1,629 MPa, **−0,9 %**.

**Desviación ≤ 10 %: se cumple en el valor máximo.**

**Límites, para no exagerar:**
- Los dos métodos acotan por abajo y por arriba. En la garganta, la integración recupera un momento 7 % menor y una fuerza 10 % menor que las aplicadas; la de fuerzas nodales, un momento 2,9 % y una fuerza 12 % mayores. En el tubo la integración cierra al 0,1 %.
- La coincidencia es del **máximo**. Punto a punto por ángulo hay diferencias mayores (RMS ≈ 11 %, ver `G2_garganta_por_angulo.png`), porque el cálculo reparte el corte parejo y el filete real lo toma también en dirección radial (0,5 MPa contra 0,28).
- Son estudios lineales, sin fatiga ni tensiones residuales.

## 2. Agujeros D1, corte (`FEM_02_Brida_D1_agujeros.ipt`, estudio «Agujeros D1 corte»)

- **Modelo:** brida Ø300 × 25, seis pasos Ø11 a R130, arandelas Ø21 × 2 y pie del cordón como resaltos. SAE 1045.
- **Carga:** de rodamiento en cada pared, con −V_i del cálculo. **Apoyo:** pie del cordón fijo y base sin fricción.
- Representa la junta **ya deslizada**, con los pernos trabajando apoyados. Es el caso desfavorable para el agujero.
- **Equilibrio nativo (malla de 2 mm):** (−523,4; 558,2) N y 368,2 N·m, igual que las cargas.

| Agujero más cargado (2, V = 595,2 N) | Malla 2 mm | Malla 1 mm |
|---|---|---|
| Tensión circunferencial máxima [MPa] | 3,51 | 3,71 |
| Percentil 99 [MPa] | 3,35 | 3,37 |
| Von Mises máxima en la pared [MPa] | 3,32 | 3,45 |

### Corrección del informe (aplicada; se adoptó k_h = 1,5 por holgura: 5,36 MPa, n = 60)

El informe calcula σ = K_t·V/[(w−d)t] con K_t = 2 + (1 − d/w)³ = 2,38 ⇒ **1,96 MPa**. Ese K_t es de una placa **traccionada a distancia**. Acá el perno **carga el agujero**: corresponde **Shigley 9.ª, Tabla A-15, Figura A-15-12 (p. 993)**. Con d/w = 11/40 = 0,275 y h/w = 0,5 se lee K_t ≈ 4,35:

σ = 4,35 · 595,2/725 = **3,57 MPa**

| | MPa | FEM máximo (3,71) | FEM percentil 99 (3,37) |
|---|---|---|---|
| Shigley A-15-12 | 3,57 | **+3,9 %** | **−5,6 %** |
| Informe actual | 1,96 | +90 % | +72 % |

El coeficiente pasa de 165,6 a 323,6/3,57 ≈ **91**. Sigue sobrando; lo que está mal es la fórmula. K_t es lectura de gráfico (±0,1). La figura pide además aumentar K_t entre 35 y 50 % si hay holgura: con M10 en Ø11 daría 4,8 a 5,4 MPa (n ≈ 67 a 60). El FEM usa presión cosenoidal sin holgura.

## 3. Agujeros D1, precarga (estudio «Agujeros D1 precarga»)

- **Carga:** 500 kgf + r/(1+r)·W_i en cada arandela (4938, 4853, 4815, 4861, 4945 y 4984 N) y resultante de la columna en el pie del cordón: F = (−523,41; 558,21; −195,87) N, M = (−228,33; −109,55; 368,15) N·m.
- **Apoyo:** base adherida a la placa. 220 207 nodos, 138 934 elementos.
- **Equilibrio nativo:** (523,4; −558,2; 29 590) N y (214,6; 109,2; −368,1) N·m, igual que el cálculo.

| Resultado | Valor |
|---|---|
| Von Mises bajo la arandela | ≈ 16 a 20 MPa; pico de borde 33 MPa |
| Normal en 24 mm alrededor de cada perno | 3794 a 4017 N |
| Rozamiento requerido en esas zonas | 0,063 a 0,096 (disponible 0,15) |
| Factor local de deslizamiento | 1,57 (perno 3) a 2,40 (perno 6) |
| Área de la base con tendencia a abrir | **19 %**, hasta ≈ 0,33 MPa (`G3_contacto_D1.png`) |

Con 500 kgf la brida queda bien apretada alrededor de los pernos, pero **entre pernos, del lado traccionado y hacia el agujero central, tiende a despegarse**. Refuerza lo señalado en `TRASPASO_PROYECTO.md`, Parte F: la precarga es baja.

**Límite:** el modelo es lineal y adherido. No es un estudio de contacto: al no poder abrir, reparte distinto que la junta real. Los factores locales no reemplazan el 1,2 global del cálculo, y la precarga de cada perno se impone como fuerza.

## 4. Avisos

- **Punto de aplicación:** estos FEM usan las mismas cargas que el motor, con F_R en el plano D2. Está pendiente aplicarla en el eje del brazo (≈ 59 mm más arriba, `TRASPASO_PROYECTO.md`, 0.4). Si se cambia, **hay que volver a correrlos**: coincidir con el cálculo no valida ese dato.
- **Escala de las capturas:** «Real». La ovalización de los agujeros es de 0,2 µm y el desplazamiento máximo, 0,3 µm en el estudio de corte.
- **Malla del agujero 5:** en el estudio de precarga quedó sin refinar. En el de corte, la corrida de 1 mm sí lo incluye.
- **Pieza FEM_02:** rehecha, porque la división de caras anterior cerraba Inventor. La versión previa está en `Respaldo_Codex/`.
- **Lectura de resultados:** `leer_fem_inventor.py` interpreta los binarios `.fmsh/.fres`, formato no documentado por Autodesk. Se validó con el equilibrio en el tubo (0,1 %), con el desplazamiento nulo en el apoyo y contra las tensiones recalculadas desde los desplazamientos. Donde Inventor usa elementos de mayor orden (raíz y agujeros), la integración pierde precisión.

## 5. Archivos

- `Capturas/F1_*`, `F2_*`, `F3_*`: pantallas nativas, con y sin malla.
- `Capturas/G1_*`, `G2_*`, `G3_*`: post-proceso de los resultados nativos.
- `garganta.py`, `fuerzas_nodales.py`, `agujeros.py`, `precarga.py`, `figuras_fem.py`: análisis. Resultados en `R1_*`, `R2_*` y `R3_*`.
- `modelar_brida_D1.py`: genera la pieza FEM_02.
