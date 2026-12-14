# Estado de Inventor y pendientes del SCARA

La referencia vigente es el [informe R01](Informe_SCARA_GrupoA.pdf). El [informe privado de cambios](INFORME_PRIVADO_CAMBIOS_R01.md) recoge las decisiones, procedencias y pasos de reproducción.

## CAD y láminas disponibles

- Columna en [CL-00_Columna_GrupoA.iam](inventor/Columna_R01/CL-00_Columna_GrupoA.iam). Tubo Ø203/183, largo 217 mm y filetes de 6 mm. Bridas, tubo y fundación están en el mismo eje.
- Eslabones [BR-01 y BR-02](inventor/Brazo_R01). Entre ejes 475 y 275 mm, alojamientos nominales y alivios para conservar las masas de la guía.
- Gripper de la Etapa 7, 1L51090 reforzado. En [Figuras_R01](inventor/Figuras_R01) están los cortes A–A abierto/cerrado, el B–B horizontal y la escena documental.
- [Láminas A4](inventor/Planos_R01) con IDW asociativo y PDF para columna, brazo y gripper.
- [Mapas FEM](inventor/FEM/Mapas_de_color) en PNG y PDF. [Resultados](inventor/FEM/Resultados) en JSON, malla y VTU.

## Datos vigentes de análisis

Los datos se generan desde [resultados.json](calculo/resultados.json). En la pose asignada con masa constructiva del efector, el plano D2 a z=270 mm recibe Fx=-523,41 N, Fy=+558,21 N y Fz=-195,87 N. En esa sección se aplican los componentes del vuelco por peso y la torsión de 368,15 N·m. No sumar en D2 el momento ya trasladado a D1. El brazo desde D2 hasta la raíz inferior es 230 mm y hasta D1 es 255 mm.

En D1, utilizar la tabla por perno de la Etapa 3. Para el modelo físico, aplicar el pretensado nominal de 500 kgf por tornillo antes del estado de carga. El caso aislado de brida usa apoyos equivalentes; el estudio de contacto conjunto debe incluir pernos, fundación, fricción y posible separación.

## Trabajo abierto

1. Confirmar el perfil de frenado en coordenadas del controlador. El análisis vigente y la sensibilidad de dos aceleraciones relativas se distinguen en la Etapa 1.
2. Cerrar el contacto con precarga en D1/D2. Documentar la fijación al piso, el tipo de rosca de D1 y el cajeado de 10 mm en la mitad D2 de la caja. Comparar garganta con la misma sección y métrica, fuera del vértice singular.
3. Elegir la transmisión de A2 y su tensión inicial, redimensionar ejes/poleas, revisar montaje y sustituir el rodamiento que no cumple. Continuar con generador y modal de sólidos después de fijar la transmisión.
4. Resolver corrección y ancho de los engranajes, regenerar solar/planetas/corona y ajustar la caja y la chaveta. La R01 da una variante geométrica de cálculo y una meta de contacto.
5. Redimensionar el eje Z y recalcular masa, deformación y alojamiento. El BNS 2525 es el caso de referencia.
6. Recuperar el margen de agarre del 1L51090 sin exceder 7 bar. Completar contacto, fatiga, tolerancias y medición del montaje.
7. Agregar los planos de fabricación definitivos y completar los de subconjuntos. Actualizar presentaciones, guion y planillas tras cerrar el CAD y la selección.

## FEM nativo de Inventor (01/12/2026)

Resuelto para el cordón tubo-brida y los seis agujeros D1. Ver [resultados](inventor/FEM_Inventor/RESULTADOS_FEM_INVENTOR.md). Ya está en el informe (Etapa 2 y Anexo E.1) con el K_t de Shigley, Fig. A-15-12. Si cambian las cargas, `build.py` avisa que hay que volver a correr Inventor.
