# Trabajo Práctico Integrador — Parte 1
## Investigación: mecanismos internos de un robot SCARA

**Robot protagonista elegido:** Epson SCARA serie **LS-B** (modelos LS3-B / LS6-B)
**Motivo:** Epson publica un *Maintenance Manual* oficial y gratuito que contiene layout de
componentes, cortes, procedimientos de desmontaje y una **lista de repuestos con referencias
numeradas** — cubre casi todos los elementos exigidos por la consigna en un solo documento.

---

## 1. Documentación constructiva localizada (fuentes citables)

| # | Documento | Fabricante | Modelo | Origen | Uso en el TP |
|---|-----------|-----------|--------|--------|--------------|
| D1 | **LS-B series Maintenance Manual, Rev.1 (EM216R4716F)** | Seiko Epson | LS3-B / LS6-B / LS10-B / LS20-B | download.epson-europe.com/robotics/Manuals/Manipulator/e_LS-B_Maintenance_r1.pdf | Fuente principal: layout, cortes, despiece, lista de repuestos |
| D2 | GX20 Series Service Manual, Rev.2 (ENSM22YR0010) | Seiko Epson | GX20 | download.epson-europe.com/robotics/Manuals/Manipulator/e_GX20_Maintenance_r2.pdf | Respaldo: capítulo "Exploded View / Parts List" |
| D3 | LS series Manipulator Manual (LS3/LS6) Rev.13 | Seiko Epson | LS3 / LS6 | files.support.epson.com/far/docs/epson_ls-series_robot_manual_ls3_ls6(r13).pdf | Especificaciones técnicas y funciones |

> Nota de citado: cada imagen que uses en el informe debe llevar al pie
> **Fabricante · Modelo · Documento (Rev.) · Página**. Ej.:
> *Seiko Epson — LS3-B/LS6-B — LS-B Maintenance Manual Rev.1 — pág. 12.*

---

## 2. Mapeo elemento mecánico → dónde se ve (manual D1, LS-B)

Página = número impreso en el pie del manual (no la página del visor PDF).

| Elemento de la consigna | Cómo aparece en el LS-B | Página (D1) |
|---|---|---|
| **Motores eléctricos** | 4 servomotores AC (J1 200W; J2/J3/J4 100W) | Layout p.12; §5.1, 6.1, 7.1, 8.1; Lista p.116 |
| **Reductores / engranajes** | Reductor **armónico** (waveform generator + flexspline + circular spline) en J1 y J2 | §5.2 p.39, §6.2 p.48; Lista p.116 |
| **Poleas y correas dentadas** | Correa Z (J3), correas U1/U2 (J4), polea intermedia | Layout p.12; §7.2 p.57, §8.2 p.72 |
| **Husillo de bolas + tuerca de bolas** | **Ball Screw Spline Unit** — eje Z (traslación vertical) | §10 p.90; Lista p.116 |
| **Estriado / spline** | Mismo **Ball Screw Spline Unit** — eje θ (giro muñeca) | §10 p.90 |
| **Rodamientos** | En reductores, poleas, husillo (incluidos en cada unidad) | §5–8; Lista p.116 |
| **Frenos** | Freno electromagnético eje Z (J3); freno J4 solo en LS6-B | §7.3 p.61, §8.3 p.83; Lista p.116 |
| **Acoplamientos** | Motor–reductor (J1/J2), motor–polea (J3/J4) | §5.1–8.1 |
| **Tornillos y uniones** | Bulones M3/M4 de bridas, tapas y fijación de motores | §5.2 p.39 (16-M3×20 / 16-M4×25), etc. |
| **Elementos estructurales** | Base, brazo #1, brazo #2, Arm Top/Bottom Cover | Layout p.12; §3 p.13 |

Imagen clave = `Imagenes_clave/01_Layout_de_partes_p12.png` (corte con TODOS los
componentes referenciados) y `02_Lista_repuestos_LS3_p116.png` (despiece con códigos).

---

## 3. Recorrido de la potencia (Parte 2 de la consigna)

Trazado a partir del layout de la pág. 12 del manual D1:

**Eje J1 (rotación brazo #1):**
Servomotor AC 200W → acoplamiento → **reductor armónico** → brazo #1

**Eje J2 (rotación brazo #2):**
Servomotor AC 100W → acoplamiento → **reductor armónico** → brazo #2

**Eje J3 / Z (traslación vertical):**
Servomotor AC 100W → **correa dentada Z** → tuerca de bolas del **ball screw spline**
→ el eje (spline shaft) sube/baja. Un **freno electromagnético** lo sostiene al cortar energía.

**Eje J4 / θ (giro de la muñeca):**
Servomotor AC 100W → **correas U1 y U2** (con polea intermedia) → tuerca del **spline**
→ el mismo eje gira sobre su propio axis.

> Detalle didáctico de oro: en el SCARA los ejes Z y θ comparten **un solo componente**
> (el ball screw spline): la parte "husillo de bolas" da la traslación y la parte "spline"
> da la rotación, de forma independiente y simultánea sobre el mismo eje.

---

## 4. Estado y próximos pasos

- [x] Robot elegido y documentación oficial descargada (D1 guardado en `Manuales/`)
- [x] 5 imágenes clave extraídas (`Imagenes_clave/`)
- [x] Fuentes citadas + mapeo de elementos + recorrido de potencia
- [x] Cortes por junta extraídos y láminas seleccionadas (`Laminas/`)
- [x] Lámina maestra con 14 referencias numeradas + capítulo "Reconocimiento del interior"
      (`01_Reconocimiento_del_interior.md`)
- [x] Segundo robot investigado: Yamaha YK-XG (manual + 4 láminas en `Laminas_Yamaha/`)
- [x] Informe final generado en Word y PDF (`Informe/Informe_Integrador_SCARA_Parte1.docx` y `.pdf`)
