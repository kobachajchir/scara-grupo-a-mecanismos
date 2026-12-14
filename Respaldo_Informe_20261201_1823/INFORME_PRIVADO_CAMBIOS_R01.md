# Informe privado de cambios R01

SCARA · Grupo A · Mecanismos y Elementos de Máquinas · 1 de diciembre de 2026

Documento de continuidad interna. El informe de entrega y la revisión de datos son los dos PDF de la carpeta superior. La copia del último par recibido, de 94 páginas en el caso del informe, está en [version_base_94p](version_base_94p). Las figuras del gripper corresponden a la variante 1L51090 de la Etapa 7.

## 1. Entrada y alcance

El encargo partió del informe unificado y del texto de la conversación anterior. El grupo confirmó el Caso A, velocidades relativas en A2, frenado acoplado, Ø203 mm exterior para la columna y exclusión de la masa de motores. Pidió propagar el peso del eje Z y del gripper, rediseñar la columna antes de recalcularla, revisar la precarga, estudiar brazos, pernos y correa, recuperar la ficha del resorte y producir CAD, planos, FEM, cortes y renders. También pidió capturas de resultados con mapa de colores.

El modelo de trabajo es una revisión de ingeniería. La columna, el brazo y el gripper se documentan con fuentes de Inventor; las corridas lineales usaron sus STEP en Gmsh y scikit-fem. El modal global usa elementos de viga y articulaciones elásticas. Los modos de fallo, límites de fabricación y estudios aún abiertos se registran al final.

## 2. Modelos fuente y geometría de la revisión

### Columna

- El conjunto activo de la documentación es [CL-00_Columna_GrupoA.iam](inventor/Columna_R01/CL-00_Columna_GrupoA.iam). Contiene fundación, bridas, tubo y dos ocurrencias del filete.
- El tubo se generó a partir del IPT anterior. Ø203 exterior confirmado por el grupo, Ø183 interior para conservar pared de 10 mm, longitud 217 mm tomada del dibujo y adoptada para este estudio. Las bridas y el tubo comparten el eje. La referencia anterior tenía un desplazamiento registrado de 3,25 mm.
- Brida D1 Ø300 × 25 mm, seis pasos Ø11 en Ø260. Brida D2 Ø270 × 13 mm, seis pasos Ø11 en Ø240. En D2 se aumentó el radio inferido del dibujo para dejar sitio a la arandela, al filete de 6 mm y al borde de la pieza. La mitad superior de la junta D2 corresponde a la caja planetaria de 17 mm, con cajeado de 10 mm en la hipótesis de agarre.
- Fundación 350 × 350 × 15 mm, R50 en esquinas, paso central Ø100 mm y patrón D1. El esquema de la guía marca ejes de anclaje en esquinas. Su fijación al piso sigue pendiente.
- Origen en la cara inferior de la fundación. D1 se ubica en z=15 mm, raíz inferior en z=40 mm y D2 en z=270 mm. La distancia desde el plano de carga hasta la raíz es 230 mm.
- La primera exportación había guardado las bridas sin pasantes. Se detectó al seleccionar las superficies cilíndricas del estudio D1. Se corrigieron los tres IPT con un corte extruido desde la cara superior, se contabilizaron seis cilindros de Ø11 por cada archivo y se volvieron a exportar columna y brida. Las antiguas mallas de columna se conservaron en una carpeta de procedencia y quedan fuera de los resultados de entrega. La base paramétrica compartida es [geometria_columna.json](inventor/geometria_columna.json).

### Brazo

- [BR-01 y BR-02](inventor/Brazo_R01) son sólidos nativos nuevos. El Eslabón 1 anterior tenía 325 mm entre centros. Se pasó a 475 mm en el primero y 275 mm en el segundo, a partir de los alcances 750 y 200 mm.
- Secciones de estudio 150 × 40 mm y 125 × 33 mm. Eslabón 1 con pasos Ø37 y Ø22 y asientos Ø62 × 18 y Ø47 × 14. Eslabón 2 con paso Ø20 en A2, paso Ø62 y asiento Ø72 × 12 en el extremo de Z. Las cotas de los asientos corresponden a las interfaces de estudio y quedan ligadas a curvas de Inventor.
- Los alivios ajustan el volumen al equivalente de Al 7075-T6 de 2,77 g/cm³. Las masas calculadas por volumen son 7,88502 y 3,16250 kg. Se dejaron paredes nominales de 15 mm en los alojamientos. Las secciones simplificadas del cálculo analítico se mantienen como referencia y los FEM de los IPT incorporan los alivios.
- La revisión de A1 y A2 evalúa flexión, torsión y corte directo. A1 se mide a Ø35 y A2 a Ø20 en el asiento, con sensibilidad por secciones mayores en el análisis de rigidez. El eje y la brida definitivos dependen del nuevo rodamiento, la fijación de la polea y el sistema de transmisión.

### Gripper

- Maestro del estudio: [Gripper_1_millon_Refuerzo_Experimental.iam](../Gripper/Gripper_1M/Modelo_3D/Gripper_1_millon_Refuerzo_Experimental.iam). Los proyectos Compacto y 1L38065 quedan como antecedentes.
- Se creó [una escena documental](inventor/Figuras_R01/Gripper_Documental_1L51090.iam) y una copia del resorte para aplicar la regla cinemática Movimiento_Compacto en 0 y 6 mm. El maestro continúa como fuente del IDW y del STEP de las piezas analizadas.
- A–A es longitudinal. B–B es transversal, a z=110 mm en las coordenadas de Inventor, profundidad de 10 mm en el plano. El recorte de detalle se usó como base del diagrama de fuerzas. La envolvente simplifica el resorte de catálogo.
- El catálogo oficial confirma alojamiento Ø50, guía Ø25, L0=89 mm, 56,6 N/mm nominal, tolerancia de rigidez ±10 %, deflexión de larga duración 35 % y de trabajo máximo 50 %. El Ø50 es una medida de alojamiento. No se usó el volumen de la envolvente para estimar la masa del resorte. [Bordignon, serie 1L](https://bordignonsprings.com/en/mold-springs/1l-series/)

## 3. Cargas y verificaciones de cálculo

### Cinemática y masa distal

La velocidad de A2 relativa a A1 es 315 °/s. La velocidad absoluta del eslabón 2 es 605 °/s. Se usan 52,5 rpm relativas en la salida A2 y 105 rpm en la polea motriz con relación 2:1. Las velocidades absolutas producen las aceleraciones centrífugas. La lectura principal conserva 950 °/s² por eslabón como magnitud absoluta de frenado nominal, triplicada en emergencia, y acopla la aceleración del pivote A2 que transmite A1. La sensibilidad donde ambos motores desaceleran sus coordenadas relativas con ese valor da 856,93 N, A1 de 470,73 N·m y A2 de 140,10 N·m. Se muestra en la Etapa 1. La confirmación del perfil del controlador es necesaria para fijar el caso de diseño más severo.

En el escenario principal se usaron 3 kg de carga y 5,919 kg estimados del eje Z con gripper. No se incluyó masa de los motores. Los 2 kg del efector de la guía se conservan como escenario de comparación. Para esa masa, la fuerza horizontal resulta 533,73 N y el par de A2 63,56 N·m. Con la estimación constructiva, suben a 765,22 N y 102,58 N·m.

El plano D2 toma Fx=-523,41 N, Fy=+558,21 N y Fz=-195,87 N. El vuelco es 102,04 N·m por peso en el plano superior. La torsión A1 de emergencia es 368,15 N·m, incluida la contribución centrífuga que no pasa por A1. Al llevar el estado de carga hacia abajo se suma el producto vectorial posición × fuerza. Los flectores son 255,44 N·m en la raíz y 273,76 N·m en D1, con diferencias de redondeo según la salida.

### Precarga D1 y D2

La fórmula antigua 2M/(NR) es una envolvente del término de flexión para seis pernos equiespaciados. En cada posición se usa W_i = -Fz/N + (Mx y_i - My x_i)/(NR²/2), donde Fz en esa ecuación es el peso positivo y los momentos están en N·mm. Con esa convención la compresión de peso resta a W. En D1, M incorpora la fuerza horizontal trasladada desde D2. La misma fuerza tiene un efecto transversal directo en el plano. Se añade vectorialmente al corte tangencial del par torsor, componente a componente por posición.

W es carga externa equivalente. La clase 7 parte de la fracción elástica C=KT/(KT+KP), que suma C·W al perno y descarga (1-C)·W de la compresión entre placas. Se mantuvo el margen de seguridad de separación x=0,3 indicado por el material de la cátedra. La condición de deslizamiento usa para cada posición V_i/μ y la descarga axial correspondiente. Se estudió también una cota de orientación que combina los máximos del mismo estado de cargas.

La demanda nominal de montaje en la pose analizada es 414,3 kgf (D1) y 431,3 kgf (D2), con μ=0,15. La cota de orientación para la misma carga es de 467,6 kgf en D1 y 455,4 kgf en D2. Se mantuvo 500 kgf nominales por perno. Estas cifras dependen de la superficie, la dispersión del apriete y la rigidez de los contactos. El par calculado es una referencia para el montaje, cuya correlación con la tensión real se debe medir.

El contraste independiente usa derivadas de posiciones y un sistema de equilibrio para los seis puntos, separado del algoritmo del motor. Pasaron 8 contrastes, con desglose por D1/D2 guardado en [contraste_revision_R01.json](calculo/contraste_revision_R01.json). La base metodológica de grupos de pernos se contrastó con [NASA RP-1228](https://ntrs.nasa.gov/citations/19900009424).

### Correa, rodamientos y engranajes

- Se mantiene 225L100 de la guía como caso de referencia. Gates 17611-T describe neopreno y fibra de vidrio para la tabla comparativa. Su rigidez axial equivalente EA es 131,22 kN para 25,4 mm de ancho. Con el ramal libre calculado, la rigidez lineal es 747 N/mm, la torsional es 1.545 N·m/rad con un ramal efectivo y el doble con dos ramales tensos. El alargamiento en el caso de emergencia extendido es 3,113 mm. La rigidez equivalente en serie con el eje A2 es 1.447 N·m/rad.
- La 8M GT2 se evaluó con 24/48 dientes y 800 mm. La 14M GT2 se evaluó con 28/56 dientes y 1.400 mm. Para cada una se recalcularon longitud de ramal, radios, fuerza, rigidez y carga sobre el rodamiento. La 8M tiene reserva teórica mínima a emergencia. La 14M tiene reserva de capacidad a la tracción, pero sus variantes de rigidez todavía exceden la flecha y quedan por debajo de la frecuencia objetivo. La aprobación de un montaje requiere espacio y tensión inicial del fabricante. [Gates, manual de diseño y montaje](https://www.gates.com/content/dam/documents-library/catalogs/powergrip-gt3-drive-design-manual-en.pdf)
- El 7204B con la correa L da FS≈0,97 y 1.601 h nominales en el escenario principal. Se calculó con la suma de ramales para una pretensión idealizada mínima y la carga al voladizo de 45 mm. El contacto solar–planeta queda en 1,30 contra la meta de 1,50. La corrección de perfil candidata +0,25/-0,25/-0,25 conserva entrecentro de 39 mm por la suma externa y la diferencia interna. El cálculo estima ancho superior a 75 mm con las mismas hipótesis de Hertz. Falta regeneración y verificación detallada del dentado, incluida la interferencia y el reparto real entre planetas.

### Eje Z y agarre

El BNS 2525 es el caso de estudio documentado. La carga, gripper y tramo móvil de eje dejan un factor de momento inferior a 3. El 4040 se estudió como alternativa de catálogo, cuyo diámetro mayor y masa obligan a redimensionar el alojamiento y repetir el cálculo global. Dos partes del conjunto de tuercas se cuentan al calcular el peso al final del brazo. En la verificación del momento sobre la tuerca estriada se distingue la parte móvil.

Con el 1L51090 y 640 N de precarga objetivo, la apertura requiere 6,49 bar y el agarre da factor 1,64, por debajo de 2. Para alcanzar 2 sólo con precarga son necesarios unos 779 N, que elevan la apertura a 7,33 bar. Mantener la apertura a 7 bar admite como máximo unos 725 N con las hipótesis actuales. El caso debe resolverse con la geometría de la cuña, el par de superficies o el accionamiento, y comprobarse con la presión en el puerto.

## 4. FEM y capturas

La entrada es [inventor/FEM/STEP/procedencia.json](inventor/FEM/STEP/procedencia.json), con rutas de Inventor, volumen y huellas de origen. El solver usa tetraedros P2, elasticidad lineal y tres tamaños nominales de malla por estudio. Los JSON conservan fuerzas y reacciones, residuo, desplazamientos y tensiones. Los archivos VTU permiten abrir los campos en un visor de resultados. Los NPZ alimentan las capturas de color. El PDF de mapas incluye campos diferentes para tensión y desplazamiento y declara la saturación visual de p98 de la superficie para evitar que una arista o un apoyo contraste todo el mapa.

- **Columna.** Ensamble STEP, fundación excluida del espécimen, cara inferior D1 fija. El apoyo directo bajo el tubo se eliminó con un alivio numérico de 0,2 mm y el filete queda como unión. Se distribuyen fuerza y momento de la Etapa 1 en el anillo superior. El máximo de Gauss en la raíz depende de la malla. La aceptación ±10 % necesita comparar la misma sección y el mismo promedio, con seguimiento de la garganta y diseño de contacto definitivo.
- **Brida D1.** Modelo aislado, placa abajo fija, medias superficies cilíndricas cargadas con el corte por perno y huellas de cabeza con la compresión nominal más el incremento de W del tornillo. Esta idealización permite examinar los agujeros y el ligamento. El contacto no lineal conjunto con pernos y fundación sigue como estudio propio.
- **Eslabones.** Asiento proximal fijo, fuerza de volumen de peso e inercia, fuerza distal repartida. En el primero se aplica también el momento equivalente de segundo eslabón y carga. Los sólidos aislados caracterizan deformación local. Los puntos (c) y (g) se calcularon en el modelo global de vigas con resortes, en ramas XY y Z.
- **Modal global.** Brazo extendido, 4/8/16 elementos por eslabón. Con 16: primera frecuencia 6,48 Hz en XY y 15,24 Hz en Z. Flechas c/g 2,14/23,50 mm en XY y 0,82/1,58 mm en Z. Límites de clase 25 Hz y 1,0/0,5 mm. El modal de sólidos en Inventor está pendiente.
- **Gripper.** Mordaza con asiento de zapata cargado y carro idealizado fijo. Lengüeta con base fija y carga cónica. Arandela con apoyo anular central, y tirante en tracción axial con rosca simplificada. Las versiones de FEM son las del maestro 1L51090. Los resultados sirven para diagnosticar flexión y concentraciones. Contacto real, fatiga, desgaste y montaje están abiertos.

## 5. Entregables y reproducción

| Artefacto | Ruta |
| --- | --- |
| Informe de entrega revisado | [Informe_SCARA_GrupoA.pdf](Informe_SCARA_GrupoA.pdf) |
| Diferencias de datos de uso interno | [Revision_de_datos_INTERNO.pdf](Revision_de_datos_INTERNO.pdf) |
| CAD de columna | [inventor/Columna_R01](inventor/Columna_R01) |
| CAD de eslabones | [inventor/Brazo_R01](inventor/Brazo_R01) |
| Planos A4 IDW/PDF | [inventor/Planos_R01](inventor/Planos_R01) |
| Cortes y renders fuente | [inventor/Figuras_R01](inventor/Figuras_R01) |
| Capturas de resultados | [Mapas_FEM_SCARA.pdf](inventor/FEM/Mapas_de_color/Mapas_FEM_SCARA.pdf) |
| Resultados editables | [inventor/FEM/Resultados](inventor/FEM/Resultados) |

Para recalcular, ejecutar el motor, el contraste R01, la generación de figuras y luego Tectonic. El contraste anterior de 35 resultados corresponde a la base de 94 páginas, no a R01. Las rutas de entrada son relativas a este proyecto salvo la instalación de Inventor MCP y la ruta del entorno de paquetes.

1. Ejecutar desde el proyecto: `python Informe_Unificado/calculo/motor.py -q` y `python Informe_Unificado/calculo/verificacion_revision.py`.
2. Figuras analíticas: `python Informe_Unificado/figuras/graficos.py`. Diagrama de fuerzas sobre el corte: `python Informe_Unificado/inventor/rotular_gripper.py`.
3. Desde `Informe_Unificado/tex`: `python build.py ../herramientas/tectonic.exe`. Las fuentes son `*.tex.in`; `tex/salida` se regenera.
4. Para Inventor, seguir [INVENTOR_MCP.md](../INVENTOR_MCP.md), usar el ejecutable de su venv con el cliente `modelar_mcp.py` y pasar la etapa deseada de `inventor/`. Los STEP de estudio se exportan con `exportar_step.py`. Las hojas se crean con `crear_planos.py` y la skill local, y las capturas nativas con `capturar_vistas.py`.
5. Para FEM, usar Python 3.12 con gmsh, scikit-fem, scipy, pyamg y meshio. Los scripts son `inventor/FEM/estudios.py`, `modal_brazo.py` y `graficar.py`. El generador de mapas usa matplotlib y los NPZ. El venv usado está en `%LOCALAPPDATA%/Temp/scara-grupoa-fem-venv`.

## 6. Trabajo que permanece abierto

1. Confirmar aceleraciones de frenado en coordenadas del controlador y el escenario de velocidad máxima. Con el perfil relativo, recalcular cargas, estados de FEM y selección.
2. Elegir la transmisión a partir del espacio y desempeño reales. Actualizar poleas, árboles y soportes de A2, cambiar la selección de rodamientos y cerrar el generador de la correa con los datos elegidos.
3. Regenerar solar, planetas, corona y carcasa. Resolver el ancho y su contacto. Completar chaveta de motor, tornillería del planetario y la brida superior para D2.
4. Cerrar la selección del eje Z y el montaje de toda la cadena. El STEP 2525 simplificado queda como referencia de análisis.
5. Resolver el déficit de agarre del 1L51090, cerrar uniones, tolerancias, temas de fabricación y probar la cinemática y las fuerzas con el hardware.
6. Cerrar el contacto con precarga de D1/D2, comparar garganta con una métrica equivalente y ejecutar el modal de sólidos. La revisión documenta resultados lineales sobre STEP de Inventor y la solución global de vigas.
7. Completar cotas de fabricación, ajustes, roscas, acabados y planos de planetario, A1, A2 y Z con sus revisiones finales. Actualizar la presentación, guion y planilla después de cerrar esas decisiones.
