# ESTADO ACTUAL DEL PROYECTO — SCARA RRPR, GRUPO A

Estado para el cierre académico del 01/12/2026. Incorpora la precarga nominal nativa, el planetario R02 en Inventor, sus láminas y el cálculo analítico de eslabones, árboles y pernos.
Carpeta raíz: `D:\ProyectoMecanismos\Trabajo Practico Integrador`. Carpeta de trabajo: `Informe_Unificado`.

**Este documento manda sobre `TRASPASO_PROYECTO.md`** en todo lo que se contradigan (sobre todo números, precarga, FEM y estado). El TRASPASO sigue siendo necesario: tiene los pedidos textuales, las correcciones del profesor, las decisiones y el detalle de cálculo de cada pendiente (Partes B a O).

---

## 1. Mensaje para pegar en el otro modelo

> Para continuar el Proyecto Integrador SCARA RRPR del Grupo A (UNER 2026), usá este estado como referencia y consultá el traspaso para el historial. La precarga nominal D1 ya está corrida y guardada, la correa se calcula con ambos ramales y el planetario R02 ya está integrado en un montaje de estudio con láminas. El gripper y el BNS 2525 se conservan y sus incumplimientos se indican en el informe. Los brazos se presentan mediante cálculo analítico. La cátedra admite documentar los criterios que quedan por debajo de lo esperado.

**Sí se puede pasar a otro modelo.** Si trabaja en esta misma PC (Codex, Antigravity, Claude Code) alcanza con abrir la carpeta raíz. Si es un chat web, ver la sección 9.

---

## 2. Reglas obligatorias

1. Español rioplatense, con símbolos y ecuaciones en 11 pt. Vocabulario de la cátedra.
2. Todo número sale del motor. Nada escrito a mano en los textos.
3. Toda fórmula tiene número, fuente, reemplazo con unidades y resultado. Nada inventado: si falta un dato, se declara como supuesto o pendiente.
4. Especificar qué criterio no cumple, el valor y su justificación. Conservar el diseño del gripper y del eje Z en esta entrega.
5. Las diferencias de datos van sólo en `Revision_de_datos_INTERNO.pdf`, no en el informe que se entrega.
6. No usar la caja de 140 mm. No pisar el CAD original. No subir a GitHub ni enviar nada afuera.
7. FEM **nativo de Inventor** para las uniones ya estudiadas. La superposición se reserva para la sensibilidad. Los brazos se documentan con cálculo analítico.
8. Antes de reemplazar un método por otro (por ejemplo, superposición en lugar de corrida nativa) hay que avisarle al usuario y explicar por qué.
9. Una sola IA por vez en la carpeta. Respaldar antes de cambios grandes.
10. Hacer la revisión visual hoja por hoja con `herramientas/Render-Pdf.ps1` cuando se solicite.

---

## 3. Qué está LISTO

### Informe y cálculo
- `Informe_SCARA_GrupoA.pdf`: etapas 1 a 8, correa de dos ramales, precarga nominal nativa, planetario R02, cálculo y diagramas de eslabones, árboles y perno de planeta. Conclusiones de cumplimiento con la masa del modelo.
- `Revision_de_datos_INTERNO.pdf`: diferencias R1 a R41.
- Motor único con dos casos: `base` (masa real, m_ZG = 5,92 kg) y `guia` (2 kg).
- Nomenclatura, datos, fórmulas y fuentes con control automático: `build.py` no compila con símbolos repetidos, referencias rotas, fórmulas sin fuente o un FEM que no corresponda a las cargas.
- `verificacion_revision.py`: 8 de 8 contrastes bien. Cubre cinemática, dinámica, M_z y pernos.

### Correcciones cerradas
- F_R aplicada en el **eje del brazo** (59 mm sobre D2): M_f D2 136,3; cordón 298,8; D1 317,4 N·m.
- K_t de los agujeros: Shigley Fig. A-15-12 (4,35), por 1,5 de holgura. n = 60.
- **Precarga de 1000 kgf** en D1 y D2, con dispersión ±30 %, deslizamiento por perno, separación, fatiga, apriete, rosca y cabeza.
- Frenan dos motores (R5), ω₂ relativa, α₁ y la convención vigente de aceleraciones, tubo Ø203 concéntrico, motores sin masa asignada, caso A y gripper 1M con resorte 1L51090.
- R40 queda con el momento resultante del caso vigente. Se acepta la diferencia del agujero 4 a corte, −10,4 %, que sigue documentada en el anexo.

### FEM nativo de Inventor (2027.2)
| Estudio | Estado | Resultado |
|---|---|---|
| Cordón tubo–brida | Corrido: 2, 1 y 0,8 mm | 3,19 / 3,19 / 3,22 MPa; por fuerzas nodales 3,39. Cálculo 3,52 (−8,8 % y −3,8 %) |
| Agujeros D1 a corte | Corrido: 2 y 1 mm | p99 3,37; máx. 3,71. Cálculo 3,57 |
| Precarga D1, 500 kgf | Corrido | 19,7 % de la base tiende a abrirse (modelo adherido); reacción en equilibrio |
| Precarga D1, 1000 kgf | **Corrida y guardada** | 17,53 % de área con tendencia a abrirse; percentil 99,9 de tracción normal, 0,425 MPa |

### CAD y planos
- `inventor/Columna_R01` (CL-00 a CL-05), `Brazo_R01`, `Montaje_R01`.
- [Planetario R02](inventor/Planetario_R02/PG-00_Planetario_R02.iam) integrado en el [SCARA R02](inventor/Montaje_R01/SCARA_R02_Montaje_Con_Planetario.iam). Pares nativos PG-01 y PG-02, dientes 13/26/65, entrecentro 39 mm, cara de 40 mm, caja centradora sobre D2 y pernos de planeta Ø15. Rodamientos representados por envolventes a dimensiones de catálogo.
- [A2-00_Estudio_PolyChain_640.iam](inventor/Montaje_R01/A2-00_Estudio_PolyChain_640.iam), copia de trabajo con la trayectoria primitiva y los volúmenes reservados para las poleas. El entrecentro es 166,96 mm. La altura del plano es de estudio. El árbol A2 nominal queda 32,9 mm por debajo de la cara inferior de la envolvente conducida.
- Láminas con IDW y PDF de columna, brazos, gripper, [planetario](inventor/Planos_R01/Planetario_R02.pdf), [articulaciones y montaje](inventor/Planos_R01/Articulaciones_y_Montaje_R02.pdf) y [transmisión A2](inventor/Planos_R01/Transmision_A2_R02.pdf), en `inventor/Planos_R01`.
- Gripper definitivo: `Gripper/Gripper_1M/Modelo_3D/Gripper_1_millon_Refuerzo_Experimental.iam`.

---

## 4. Precarga nominal de 1000 kgf corrida y guardada en Inventor

El estudio «Agujeros D1 precarga» de `inventor/FEM_Inventor/FEM_02_Brida_D1_agujeros.ipt` terminó a las 19:24:15. La pieza se guardó a las 19:24:25 en la sesión existente de Inventor.

| Parámetro | sa_24 | sa_25 | sa_26 | sa_27 | sa_28 | sa_29 |
|---|---|---|---|---|---|---|
| Fuerza [N] | 9850,60 | 9752,62 | 9704,74 | 9754,84 | 9852,82 | 9900,70 |

Se aplicó $P_a+W_i r/(1+r)$ en cada arandela. Las reacciones leídas fueron (523,4; −558,2; 59 010) N y (243,6; 136,4; −368,1) N·m. Son compatibles con el equilibrio a la precisión de la pantalla.

El Anexo E.1 toma `R3_precarga.json`, `reacciones_nativas.json`, `F3_precarga_1000_malla_r.jpg` y `G3_contacto_D1.png` de la corrida nativa. La superposición daba 17,43 % de área con tendencia a abrirse, frente a 17,53 % nativo. Las sensibilidades a 700 y 1300 kgf siguen calculadas por superposición. El apoyo adherido permite ubicar las regiones que tienden a abrirse. La separación efectiva requiere un estudio de contacto.

Se conservan los respaldos de las corridas de 500 y 1000 kgf por separado. Ver [resultados de Inventor](inventor/FEM_Inventor/RESULTADOS_FEM_INVENTOR.md).

---

## 5. Números vigentes

| Magnitud | Masa real | Guía (2 kg) | Estado con masa real |
|---|---|---|---|
| F_R [N] | 765,2 | 533,7 | |
| M_z [N·m] | 368,2 | 247,7 | |
| M_f D2 / cordón / D1 [N·m] | 136,3 / 298,8 / 317,4 | 96,8 / 209,3 / 222,1 | |
| σ_w cordón [MPa] | 3,52 | 2,42 | Cumple: n = 55, fatiga 12 |
| Tubo, n | 117 | 171 | Cumple |
| Agujeros, n | 60 | 89 | Cumple |
| P requerida D2 / D1 [kgf] | 421 / 431 | 285 / 292 | Cumple con P_a = 1000 |
| n deslizamiento mínimo (−30 %), D2 / D1 | 1,72 / 1,62 | 2,55 / 2,39 | Cumple |
| n estático con +30 %, D1 | 2,63 | 2,63 | Cumple |
| n fatiga D1 / cabeza D1 | 2,86 / 2,68 | 2,87 / 2,68 | Cumple |
| n rosca en placa D1 | 3,09 | 3,10 | Cumple |
| M_t,A2 [N·m] | 102,6 | 63,6 | |
| Correa L: n estático / normal | **0,10 / 0,29** | **0,16 / 0,47** | **NO cumple** |
| Rodamiento 7204B, FS | **0,66** | 1,10 | **NO cumple**; incluye pretensión y momento tangencial de la carga colgante |
| SKF 7307 en A2, FS | 2,28 | 3,80 | Alternativa analítica con árbol y alojamiento nuevos |
| Contacto solar–planeta, ancho 28 / 40 mm | **1,30** / 1,55 | 1,58 / 1,89 | Con 40 mm y 20 % de sobrecarga por planeta baja a **1,41** |
| BNS 2525, n (mín. 3,0) | **1,66** | **2,96** | **NO cumple**. Con la carga de servicio del modelo, n = 2,25 |
| Gripper, S (mín. 2) | **1,64** | **1,64** | **NO cumple**. Gripper de 3,26 kg y conjunto móvil de 5,92 kg frente a 2,00 kg de referencia |
| δ_XY / δ_Z del conjunto [mm] (máx. 1,0 / 0,5) | **15,02 / 1,81** | **9,45 / 1,21** | **NO cumple** |
| f₁ / f_Z [Hz] (mín. 25) | **8,4 / 15,0** | **10,7 / 18,3** | **NO cumple** |

Los eslabones aportan 0,96 mm en horizontal y 0,64 mm en vertical con los giros en el punto de carga. Bajo el modelo de vigas, los márgenes a fluencia son 57,3 y 27,3. La correa L idealizada aporta 9,41 mm en horizontal. El cálculo por secciones incluye flexión, torsión y corte. Con el objetivo estático adoptado de n = 2, el perno liso de planeta requiere Ø12,9 mm como mínimo. El Ø15 nominal compatible con el rodamiento da n = 3,12.

---

## 6. Límites documentados y trabajo que queda abierto

- La correa L no cumple. La Gates Poly Chain GT Carbon 8MGT-640-36 queda a nivel de estudio de envolventes, con cotas de montaje, tensor, rigidez y pretensión por resolver.
- El 7204B no cumple con la masa real. El 7307 BECBP pasa la comparación preliminar y requiere un alojamiento y un árbol compatibles. Con chavetero, el árbol A2 de Ø20 da n = 0,90 y el estudio Ø35 da n = 4,57. El árbol A1 de Ø30 con chavetero da n = 1,68 y Ø35 da n = 2,66. Quedan ajustes y fatiga de detalle para fabricación.
- El planetario R02 está modelado y dibujado. Para fabricar, quedan por definir fijación de corona, tapa, retención axial, tolerancias y reparto real entre planetas.
- El eje Z y el gripper conservan la configuración actual. En una revisión futura del gripper habría que recalcular la masa, el centro de masa y la inercia, el frenado y las cargas transmitidas, y el agarre con su resorte y la presión de apertura.
- La frecuencia es una estimación analítica. El contacto real de D1 y un modal de sólidos quedan fuera del alcance de esta revisión. Se adopta la geometría R01 de la columna para el montaje.
- La presentación, el guion y las planillas previas conservan cifras de revisiones anteriores.

---

## 7. Qué falta VERIFICAR

- **El PDF recompilado queda pendiente de revisión hoja por hoja.**
- El bloque nuevo de precarga **no tiene recálculo independiente**. Tampoco correa, rodamientos, ejes, eslabones y flechas.
- `verificacion_independiente.py` está **obsoleta** (geometría y masas viejas). El «35 de 35» no vale.
- Comparar el informe con `version_base_94p/`: confirmar que no se perdió nada que gustaba (simbología, datos por etapa, paso a paso).
- K_t de 4,35 leído de un gráfico: ±0,1.
- FEM de Codex (`inventor/FEM`): columna no convergida y lengüeta sin discutir. Sólo contraste.
- Posibles archivos perdidos al cerrarse Inventor: `Dibujo2`, `Dibujo3`, `Dibujo11` y `Porta_Planetarios`, si tenían cambios sin guardar. Los debe mirar el usuario.

### Para consultar con la cátedra o el grupo
Se explicitan en el informe la convención vigente, los dos casos de masa y la distinción entre los pernos de las uniones y los pernos Ø15 del planetario. Guardar L3 y L4 y las referencias de la guía para una consulta futura si es necesaria.

---

## 8. Cómo recompilar y trampas

Desde `Informe_Unificado/tex`, con `C:\Python312\python.exe`, en este orden:

```powershell
python ../calculo/motor.py -q
```
```powershell
python -X utf8 ../figuras/graficos.py
python -X utf8 ../figuras/diagramas_estructura.py
```
```powershell
python -X utf8 build.py ../herramientas/tectonic.exe
```

- Se edita `tex/*.tex.in`, `registro.py`, `revision.py`, `fem_apendice.py` y `motor.py`. **Nunca** `tex/salida/`.
- Ejecutar `verificacion_revision.py` o la revisión visual del informe si el usuario solicita esas comprobaciones.
- Si cambian σ_w, los cortes por perno o la precarga, hay que volver a correr el FEM o `build.py` corta. Es a propósito.
- COM de Inventor: `C:\Users\kobac\AppData\Local\MCP\inventor-mcp\.venv\Scripts\python.exe`. MCP descrito en `INVENTOR_MCP.md` (raíz).
- `superposicion.py` necesita scipy y pyamg: `C:\Users\kobac\AppData\Local\Temp\scara-grupoa-fem-venv\Scripts\python.exe` (carpeta temporal, puede borrarse).
- Cambiar una fuerza por COM: `ComponentDefinition.Parameters.Item('sa_24').Expression = '9850,60 N'`, con coma decimal.
- No usar SplitFaces por COM: cerró Inventor. No usar heredoc de bash para texto con `\v` o `\n`: rompe las barras.
- Para ver el mapa en escala real: `FeaResultScaleCmd`, opción Real. En escala ampliada, los agujeros se ven deformados y no lo están.

---

## 9. Archivos que hay que incluir

### Si el otro modelo trabaja en esta PC
Toda la carpeta raíz. No hay que copiar nada.

### Si es un chat web
`Informe_Unificado/PAQUETE_PARA_OTRO_MODELO.zip` contiene esta actualización del informe. Para trabajar en Inventor hace falta abrir también el proyecto local, con el CAD y los FEM pesados:

| Archivo | Para qué |
|---|---|
| `ESTADO_ACTUAL_PROYECTO.md` | Este documento. **Leer primero** |
| `TRASPASO_PROYECTO.md` | Pedidos, decisiones y detalle de cada pendiente |
| `Informe_SCARA_GrupoA.pdf` | Informe actual |
| `Revision_de_datos_INTERNO.pdf` | Diferencias R1 a R41 |
| `INFORME_PRIVADO_CAMBIOS_R01.md`, `PENDIENTES_INVENTOR.md`, `LEEME.md` | Contexto (Codex e Inventor) |
| `calculo/` | Motor, resultados y verificaciones |
| `tex/` sin `salida/` | Textos, registro, anexo FEM y compilador |
| `figuras/` (scripts e imágenes) | Gráficos |
| `inventor/` (scripts, `.json`, `.md`, capturas) | FEM sin binarios |
| `fuentes/` | Gates, THK, Bordignon y Guías 3 y 4 |
| `Enunciados/` | Guías 1 a 7 y hoja de datos |

Las clases 4 a 10, «Precarga», Shigley y Norton se conservan en la carpeta raíz. Los montajes y estudios nativos de Inventor requieren el proyecto local.

### Desactualizados: no usar como fuente de números
`Presentacion_GrupoA.pptx`, `Presentacion_Final/`, `Guion_Exposicion_GrupoA.docx`, Excel de `Parte 2 - Diseño/Calculos`, los `Informe*.pdf` de la raíz y `verificacion_independiente.py`.

### Respaldos
`Respaldo_Informe_20261201_1733`, `_1751` y `_1823` (raíz); `inventor/FEM_Inventor/Respaldo_*`; `version_base_94p/`.
