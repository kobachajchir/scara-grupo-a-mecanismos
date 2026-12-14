# Reconocimiento del interior — Epson SCARA LS-B (LS3-B / LS6-B)

Todas las láminas provienen del documento **D1: Seiko Epson — LS-B series Maintenance
Manual, Rev.1 (EM216R4716F)**. Al pie de cada una debe citarse *Fabricante · Modelo ·
Documento (Rev.) · Página*.

Las láminas están en `Investigacion/Laminas/`.

---

## LÁMINA 0 — Lámina maestra con referencias numeradas
`Lamina_0_MAESTRA_referencias_numeradas.png`
Fuente: LS-B Maintenance Manual Rev.1, pág. 12 ("Layout of Maintenance Parts", Standard-model).

Corte lateral del robot con los elementos mecánicos referenciados. Es la lámina que articula
todo el reconocimiento y el recorrido de la potencia.

| Ref. | Elemento (ES) | Categoría (consigna) | Función en la máquina |
|:---:|---|---|---|
| 1 | Servomotor Joint #1 (200 W) | Motor eléctrico | Acciona la rotación del brazo #1 (eje J1) |
| 2 | Reductor armónico Joint #1 | Reductor / engranaje | Reduce velocidad y multiplica par del motor J1 → brazo #1 |
| 3 | Servomotor Joint #2 (100 W) | Motor eléctrico | Acciona la rotación del brazo #2 (eje J2) |
| 4 | Reductor armónico Joint #2 | Reductor / engranaje | Reduce velocidad y multiplica par del motor J2 → brazo #2 |
| 5 | Servomotor Joint #3 (100 W) | Motor eléctrico | Acciona la traslación vertical (eje Z) |
| 6 | Correa dentada Z | Correa dentada / polea | Transmite el giro del motor J3 a la tuerca del husillo de bolas |
| 7 | Servomotor Joint #4 (100 W) | Motor eléctrico | Acciona el giro de la muñeca (eje θ) |
| 8 | Correa dentada U1 | Correa dentada / polea | Primer tramo de transmisión del motor J4 hacia el eje θ |
| 9 | Correa dentada U2 | Correa dentada / polea | Segundo tramo de transmisión hacia la tuerca del spline |
| 10 | Polea intermedia | Polea | Reenvía el giro entre las correas U1 y U2 |
| 11 | Ball Screw Spline Unit | Husillo de bolas + estriado (spline) | Eje que sube/baja (husillo) y gira (spline) simultáneamente |
| 12 | Freno electromagnético Joint #3 | Freno | Sostiene el eje Z al cortar energía (evita caída por gravedad) |
| 13 | Freno Joint #4 (solo LS6-B) | Freno | Retiene el giro θ al cortar energía |
| 14 | Arm Top / Bottom Cover + brazos | Elemento estructural | Aloja y soporta motores, correas y husillo |

> Rodamientos (categoría de la consigna): están integrados en las unidades 2, 4, 10 y 11
> (cross roller bearing del reductor, rodamientos de las poleas y del husillo). Se ven en detalle
> en la Lámina 2.
> Acoplamientos y tornillos/uniones: se aprecian en las Láminas 1 y 3.

---

## LÁMINA 1 — Joint #1: motor + reductor (orientación)
`Lamina_1_Joint1_motor_y_reductor_p34.png`  ·  Fuente: pág. 34.

Muestra en el robot completo la ubicación del **motor J1** (en la base) y el **reductor J1**
sobre él. Sirve para explicar el primer tramo del recorrido de potencia:
servomotor → reductor armónico → brazo #1.

| Ref. | Elemento | Categoría |
|:---:|---|---|
| A | Joint #1 motor | Motor eléctrico |
| B | Joint #1 reduction gear unit | Reductor (armónico) |

---

## LÁMINA 2 — Despiece del reductor armónico (foto real)
`Lamina_2_Despiece_reductor_armonico_p50.png`  ·  Fuente: pág. 50.

Fotografía de las piezas del reductor desmontado. Es la prueba de que Epson usa un
**reductor armónico (harmonic drive)** y permite nombrar sus componentes.

| Ref. | Elemento | Categoría |
|:---:|---|---|
| A | Waveform generator (generador de onda) | Engranaje/reductor |
| B | Flexspline (corona flexible) | Engranaje/reductor |
| C | Circular spline (corona rígida) | Engranaje/reductor |
| D | Cross roller bearing unit (rodamiento de rodillos cruzados) | Rodamiento |
| E | O-rings (juntas) | Unión/sellado |

---

## LÁMINA 3 — Eje Z: motor J3, correa Z y spline plate
`Lamina_3_EjeZ_motorJ3_Zbelt_splineplate_p58.png`  ·  Fuente: pág. 58.

Corte del interior del brazo #2 con la transmisión del eje Z.

| Ref. | Elemento | Categoría |
|:---:|---|---|
| A | Joint #3 motor unit | Motor eléctrico |
| B | Z belt (correa dentada) | Correa dentada |
| C | Spline plate (placa del spline) | Elemento estructural / soporte |
| D | Motor mounting screws | Tornillos y uniones |

Recorrido: motor J3 → polea → **correa Z** → tuerca de bolas del husillo → el eje sube/baja.

---

## LÁMINA 4 — Eje θ (muñeca): motor J4 y correas U1/U2
`Lamina_4_EjeTheta_J4_correas_U1_U2_p66.png`  ·  Fuente: pág. 66.

Corte del brazo con la doble transmisión por correa hacia el giro de la muñeca.

| Ref. | Elemento | Categoría |
|:---:|---|---|
| A | Joint #4 motor | Motor eléctrico |
| B | U1 belt | Correa dentada |
| C | U2 belt | Correa dentada |

Recorrido: motor J4 → **correa U1** → polea intermedia → **correa U2** → tuerca del spline
→ giro de la muñeca (θ).

---

## LÁMINA 5 — Lista de repuestos (despiece codificado)
`Lamina_5_Lista_repuestos_despiece_p116.png`  ·  Fuente: pág. 116.

Tabla oficial de repuestos: nombre, código de parte y sección de referencia. Documenta la
existencia de cada elemento (4 servomotores, reductores J1/J2, correas Z/U1/U2, freno
electromagnético, ball screw spline) con su número de parte del fabricante.
