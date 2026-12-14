# Estado de Inventor y pendientes del SCARA

La referencia vigente es el [informe](Informe_SCARA_GrupoA.pdf) junto con el [estado actual](ESTADO_ACTUAL_PROYECTO.md). El [informe privado de cambios](INFORME_PRIVADO_CAMBIOS_R01.md) conserva los pasos de la revisión anterior.

## CAD y láminas disponibles

- Columna en [CL-00_Columna_GrupoA.iam](inventor/Columna_R01/CL-00_Columna_GrupoA.iam). Tubo Ø203/183, largo 217 mm y filetes de 6 mm. Bridas, tubo y fundación están en el mismo eje.
- Eslabones [BR-01 y BR-02](inventor/Brazo_R01). Entre ejes 475 y 275 mm, alojamientos nominales y alivios para conservar las masas de la guía.
- [Estudio Poly Chain 640 en A2](inventor/Montaje_R01/A2-00_Estudio_PolyChain_640.iam). Copia del montaje documental con los dos volúmenes de reserva y una trayectoria primitiva editable a 166,96 mm entre centros. El eje A2 nominal llega a z = 465 mm y la envolvente de la polea conducida empieza en z = 497,9 mm con el plano de correa supuesto en z = 518 mm. Falta diseñar la prolongación del eje, su acople al buje y la corredera del motor. Las envolventes representan diámetros de pestaña y anchos de catálogo, con margen ocupado por el volumen cilíndrico completo.
- [Planetario R02](inventor/Planetario_R02/PG-00_Planetario_R02.iam) generado a partir de los pares nativos solar–planeta y planeta–corona, con cara de 40 mm. Está integrado con su caja centradora en el [montaje SCARA R02](inventor/Montaje_R01/SCARA_R02_Montaje_Con_Planetario.iam). Incluye pernos lisos de planeta Ø15 y envolventes nominales de rodamientos.
- Gripper de la Etapa 7, 1L51090 reforzado, y eje Z BNS 2525. Se conservan con sus incumplimientos documentados. En [Figuras_R01](inventor/Figuras_R01) están los cortes del gripper.
- [Láminas A4](inventor/Planos_R01) con IDW asociativo y PDF para columna, brazos, gripper, planetario, articulaciones con montaje y estudio de las poleas de A2.
- [Mapas FEM](inventor/FEM/Mapas_de_color) en PNG y PDF. [Resultados](inventor/FEM/Resultados) en JSON, malla y VTU.

## Datos vigentes de análisis

Los datos se generan desde [resultados.json](calculo/resultados.json). En la pose asignada con masa constructiva del efector, F_R actúa en el **eje del brazo**, z = 329 mm (59 mm sobre D2). Reducidas al plano D2 (z = 270 mm) las cargas son F = (−523,41; 558,21; −195,87) N y M = (−134,55; −21,61; 368,15) N·m. Momentos flectores: D2 136,3; cordón 298,8; D1 317,4 N·m.

En D1, utilizar la tabla por perno de la Etapa 3. El pretensado nominal de cálculo es de 1000 kgf por tornillo. Se acepta la diferencia de −10,4 % del agujero 4, consignada en el anexo. El apoyo adherido aproxima la tendencia a apertura.

## Trabajo abierto para fabricación o revisiones futuras

1. Completar el montaje de la alternativa Gates Poly Chain GT Carbon 8MGT-640-36. Quedan las cotas de montaje, el tensor, la rigidez y la pretensión para definir ejes y alojamientos definitivos.
2. Definir ajustes, tapa, fijación de corona y retención axial de pernos del planetario. El contacto solar–planeta con reparto desigual y la fatiga quedan como límites del estudio.
3. El eje A2 nominal conserva su geometría en el montaje. `A2-02_Eje35_Estudio.ipt` muestra el diámetro candidato para el SKF 7307 BECBP. Quedan los escalones, el chavetero y el alojamiento para fabricación.
4. Los brazos están calculados como vigas y la frecuencia es analítica. Una revisión futura puede incorporar las flexibilidades de apoyos y contacto y contrastar la frecuencia.
5. Para revisar el gripper en el futuro, recalcular propiedades de masa, frenado y cargas, agarre y presión de apertura. El conjunto móvil calculado pesa 5,92 kg y el resorte actual da S = 1,64. El BNS 2525 da n = 1,66 en emergencia con masa real.
6. La presentación, el guion y las planillas anteriores conservan cifras de otras revisiones.

## FEM nativo de Inventor (01/12/2026)

Resuelto para el cordón tubo-brida, el corte en los seis agujeros D1 y la precarga nominal de D1 a 1000 kgf con apoyo adherido. El estudio se guardó después de terminar a las 19:24:15. Ver los [resultados](inventor/FEM_Inventor/RESULTADOS_FEM_INVENTOR.md) y el Anexo E.1. Si cambian las cargas, `build.py` avisa que hay que volver a correr Inventor.
