# Revisión inicial del gripper — 10/11/2026

## Alcance y fuentes

Se leyeron CONTEXTO_Handoff.md y PLAN_Gripper.md completos, la Guía N°7 (texto y página renderizada, incluido corte A-A), la hoja Parametros y el Resumen de la planilla, y el texto de la memoria de Parte 2. Se identificó la Clase 5 y su consigna de comprobación con Inventor. Los valores del traspaso son antecedentes de diseño; no constituyen verificación independiente de todos los cálculos.

La sección 7.2 del plan contiene valores preliminares: usar los de la planilla actual (beta 12°, carrera 12 mm, espesor 12 mm), no beta 15°, carrera 25 mm ni espesor 15 mm de esa sección. El plano de la guía no acota beta: los 15° provienen de una estimación del dibujo.

## Conexión comprobada

- Servidor local: D:\MCP Inventor\inventor-mcp.
- Protocolo utilizado: MCP stdio real, inicialización, listado de 36 herramientas, connect y execute_python mediante el SDK MCP instalado en Python 3.13.
- Respuesta: Connected to running Inventor 2027.
- Primera inspección: sin documentos abiertos.
- El cliente funciona fuera del aislamiento del shell. No se modificó configuración global ni código del servidor.
- Scripts reproducibles en Calculos/generador: inspeccionar_inventor_mcp.py y leer_interfaz_inventor.py. El segundo abre documentos para inspección y solicita cierre sin guardar.
- La primera lectura del eje devolvió parámetros y masa; falló al consultar Face.RangeBox, propiedad no disponible por este despacho COM. Se cambió a lectura de vértices. La siguiente inspección conjunta del eje y robot agotó el tiempo de espera de 75 s: no se da por verificado el ensamblaje completo ni la causa del bloqueo.

## Interfaz leída de Eje_z.ipt

- D_husillo = 16 mm; L_z = 300 mm.
- D_brida = 50 mm; T_brida = 10 mm.
- Caja envolvente: X/Y = -25 a +25 mm; Z = -10 a 300 mm.
- Masa COM: 0,6180408104 kg.
- Dos operaciones de extrusión. No se identificó en la lista de operaciones un patrón de agujeros de montaje. Falta definir la fijación del soporte a la brida y comprobar su orientación en el robot.

## Hallazgos de integración

1. **Tope de apertura necesario.** L1 = 104,0929 mm y Ls = 87,75 mm dejan 16,3429 mm hasta bloque. La carrera de trabajo calculada es 12 mm, con 4,3429 mm de separación total restante hasta bloque. El cilindro tiene 25 mm nominales: no se puede permitir esa carrera completa con este resorte. Diseñar tope mecánico verificable a 12 mm y verificar su resistencia y tolerancias.
2. **Revisar regulación a 7 bar.** Con los mismos supuestos del cálculo (Fret = 60 N, eta = 0,95, A = 1665 mm²), la fuerza disponible alcanzaría la carga a bloque alrededor de 6,59 bar si no hay tope. Es una estimación cuasiestática, no una presión admisible certificada. No presentar 7 bar como solución completa sin limitación de carrera.
3. **Presupuesto de masa.** Eje Z 0,6180 kg + cilindro y resorte 1,1819 kg = 1,7999 kg. Quedan aproximadamente 0,2001 kg para soporte, conos, mordazas, guías y fijaciones dentro de los 2 kg supuestos. La masa de cilindro/resorte es la de la planilla; no fue medida en CAD en esta revisión.
4. **Guiado del resorte.** Diámetro interior 33,5 mm frente a tornillo M8: el tornillo solo no constituye una guía ajustada. Diseñar buje o alojamiento, holguras, ventilación y extremos compatibles con toda la carrera.
5. **Espacio real.** El resorte necesita 104,09 mm instalado y 92,09 mm abierto. La guía es esquemática y no permite asumir que ese alojamiento entra conservando sus proporciones.
6. **Supuestos pendientes.** Aceleración Z, interpretación y unión de conos, beta, rozamientos y fuerza del resorte interno. El margen combinado de fuerza y vuelco del Resumen es 1,33, aunque la fuerza de apriete se dimensionó inicialmente con S = 2; no confundir ambos coeficientes.

## Próximo trabajo concreto

Resolver apertura del robot completo; confirmar posición de brida y fijación. Desarrollar disposición dimensional con alojamiento del resorte, guía y topes; recién entonces crear piezas y comprobar movimiento e interferencias. Verificar el resorte con el Generador de Inventor. No se crearon ni modificaron modelos CAD ni se guardó ningún documento de Inventor durante esta revisión. Modelo 3D/ no se tocó.
