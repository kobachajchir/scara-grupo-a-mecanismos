# Cierre técnico del gripper - 11/11/2026

Alcance autorizado: verificar resorte con Design Accelerator y seleccionar una
alternativa comercial; FEM y comprobaciones de uniones, tornillos y contactos;
consulta técnica a cátedra; tolerancias, ajustes y fabricación de los planos.
Parte 2 excluida expresamente: conservar archivos y verificar sus huellas al terminar.
Vida objetivo aportada por el usuario: aproximadamente 10.000 ciclos.
Presión neumática máxima confirmada por el usuario: 7 bar.

## Trabajo en curso

- [x] Detectar Inventor 2027, Design Accelerator y análisis de tensión disponibles.
- [x] Registrar SHA-256 inicial de los archivos de Parte 2.
- [x] Crear ensamblaje independiente `Resorte/Comprobacion_Resorte.iam`.
- [x] Crear copias de mordaza, lengüeta y soporte en `FEM/`.
- [x] Ejecutar y guardar transcripción íntegra del informe nativo del Generador de resortes (resultado positivo; advertencia de paso fuera de recomendación).
- [ ] Selección comercial: candidata 1L38050 identificada; falta adaptar el CAD y comprobar el conjunto y sus tolerancias.
- [ ] Ejecutar FEM, documentar cargas/apoyos/material y comprobar convergencia.
- [ ] Verificar uniones, tornillos, roscas, apoyos y contactos.
- [ ] Corregir cualquier fallo antes de trasladar resultados al diseño vigente.
- [ ] Completar cotas funcionales, tolerancias y notas de fabricación.
- [ ] Renderizar y revisar todos los planos finales.
- [ ] Dejar consulta lista para cátedra, sin atribuir una confirmación inexistente.
- [ ] Actualizar índice, memoria, datos y comprobación de integridad de Parte 2.

## Contraste del generador

Ya se ejecutó el cálculo nativo con d7/D60/Na3/L0=62, G78500 MPa,
F1=618,0815 N y F8=836,2279 N. Coinciden k36,358 N/mm, L1=45,
L8=39, Wahl1,171 y tensiones322,350/436,121 MPa.
El primer intento usaba extremos asimétricos; se repitió con extremos
simétricos cerrados y amolados para la comparación de altura límite.
El selector nativo de fatiga comienza en 100 miles de flexiones: se eligió
100.000 ciclos para contrastar conservadoramente el objetivo de 10.000.

Con extremos simétricos, el informe nativo resultó positivo: Lminf=38,6 mm
y L8=39 mm. Inventor advierte que el paso libre de 16 mm queda por debajo
del rango recomendado de 0,3 D a 0,6 D. Se conserva el informe HTML y texto.

El primer FEM de la lengüeta actual arrojó 423 MPa en la región evaluada,
frente a fluencia asumida de 310 MPa. Es un resultado preliminar de elasticidad
lineal con pie empotrado y carga distribuida: requiere refuerzo y convergencia.
No usar el diseño actual como validado. Resultado y malla en `FEM/`.

## Revisión de refuerzo en curso

Se conserva el diseño vigente y se creó `Revision_Refuerzo/Gripper_Refuerzo_Experimental.iam` con lengüetas más gruesas, cono interior adaptado y tuerca de menor diámetro. El análisis de interferencias entre cono, tuerca y lengüetas no detectó penetraciones en siete posiciones de 0 a 6 mm; eso no prueba contacto, montaje, tolerancias ni resistencia. Persisten penetraciones de tornillos en agujeros de rosca simplificados que deben tratarse en el diseño detallado.

El FEM de la lengüeta reforzada con mallas nominales de 1,4 y 1,0 mm, cargas equivalentes y pie idealmente empotrado dio respectivamente 120,5 y 107,3 MPa en la región definida, frente a 423 MPa de la versión anterior con 1,4 mm. El pico de integración global subió de 194,6 a 228,8 MPa al refinar, frente a fluencia supuesta de 310 MPa: no está demostrado que ese máximo haya convergido. El modelo ignora la flexibilidad y contacto de los tornillos, por lo que no acredita la unión. No trasladar la revisión al modelo definitivo sin cerrar estas verificaciones.

La primera malla de la mordaza de aluminio, 4 mm nominales, dio pico global 80,5 MPa frente a fluencia supuesta 240 MPa, con desplazamiento máximo 0,297 mm y apoyo rígido idealizado. Es solo un diagnóstico preliminar, sin convergencia ni contacto detallado con la zapata y la guía.

Se encontró también el resorte comercial 1L38065, que proporciona más margen de presión calculado que 1L38050; ver `Resorte/Seleccion_comercial_preliminar.md`. Existe una segunda propuesta de montaje en `Revision_Refuerzo/Gripper_1L38065_V2.iam`: guía, arandela y tirante nuevos, y cilindro anular que representa solamente la envolvente del resorte. La primera propuesta interfería con la guía; en la segunda no se detectaron penetraciones entre las cuatro piezas revisadas en posiciones cada 1 mm, ni con los restantes componentes en 0, 3 y 6 mm salvo las roscas simplificadas del tirante. El tirante emplea una cabeza especial baja de 3 mm, cuya resistencia y fabricación no están verificadas. No usar la masa del cilindro anular como masa del resorte. Los planos, la memoria, la planilla y la animación anteriores no representan esta propuesta.

La arandela original de Ø70 mm se calculó de manera conservadora con propiedades asumidas de aluminio; para 836 N, el pico de cuadratura local fue 313 MPa frente a 240 MPa asumidos, en una malla. La concentración debe analizarse por convergencia y contacto; no extrapolar esa comprobación a la arandela de Ø42 mm propuesta para el resorte comercial.

La arandela V2 de Ø42 mm tiene un primer FEM propio: fuerza 912,787 N distribuida sobre el anillo supuesto R10–20 mm, apoyo inferior R≤7,5 mm y acero asumido E=210.000 MPa, fluencia 310 MPa. Malla nominal 1,8 mm, pico de cuadratura 137,1 MPa, desplazamiento máximo 0,0093 mm. Resultado en `Revision_Refuerzo/FEM_Comercial/`; es preliminar: no hay convergencia ni contacto real con el resorte o con la cabeza especial, y el material debe especificarse y comprobarse.

## Hipótesis abiertas

az=10 m/s²; beta=12°; ambos conos solidarios al tirante. No hay respuesta de
cátedra en esta conversación. La consulta se preparará, sin enviarla a un
destinatario no identificado. La animación previa sigue siendo cinemática.
