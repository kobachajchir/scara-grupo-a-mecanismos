# Gripper Grupo A para objetivo de un millón de ciclos

## Archivos principales

- `Modelo_3D/Gripper_1_millon_Refuerzo_Experimental.iam`: ensamblaje con resorte comercial 1L51090 representado por una envolvente, guía nueva, tirante, arandela reforzada y mordazas con nervios. Las 30 referencias se comprobaron dentro de `Modelo_3D/`.
- `Modelo_3D/Gripper_1M_Refuerzo_Envolvente.step`: exportación del mismo modelo; conserva la simplificación del resorte.
- `Planos/Gripper_1M_Refuerzo_Planos_Preliminares.pdf` y `.idw`: vistas generales A4, únicamente con cotas envolventes.
- `Planos/Gripper_1M_Refuerzo_Corte_AA_Preliminar.pdf` y `.idw`: corte nativo A-A del modelo, no representa las espiras reales.
- `Calculos/Calculo_Comparativo_1M.xlsx`: comparación de fuerzas y tolerancias entre el resorte previo y el 1L51090. Sus hipótesis deben verificarse antes de usarlo para seleccionar piezas.
- `Documentacion/Informe_Gripper_1M_Preliminar.pdf`: memoria de cálculo y estado de verificaciones.
- `Videos/Accionamiento_Corte_AA_Aire_1M_Preliminar.mp4`: movimiento cinemático en corte con aire indicado en azul en la cámara del lado del vástago. El volumen azul es ilustrativo, no una simulación neumática; el resorte es una envolvente y no sus espiras reales. `Videos/Escena_Corte_1M.iam` conserva la escena editable.
- `Verificaciones/`: resultados JSON, mallas y geometría STEP de los estudios preliminares. En `FEM/` está la mordaza sin nervios; en `FEM_Nervios/`, la versión reforzada.

## Estado técnico

**Prototipo de diseño, no aprobado para fabricación ni para levantar carga.** La carga representada es de 3 kg y diámetro 87,5 mm; la presión máxima disponible es 7 bar. El resorte 1L51090 es una alternativa de catálogo pero su geometría real, masa, tolerancias de montaje y vida específica no fueron confirmadas. El límite de 7 bar deja un margen calculado de solo 0,13 bar en el escenario considerado.

Inventor comprobó el recorrido de la versión sin nervios en pasos de 1 mm y las interferencias de ambas versiones en 0, 3 y 6 mm. Las superposiciones registradas de la versión con nervios corresponden a roscas simplificadas, que requieren comprobación de uniones. El FEM lineal de la mordaza con nervios estimó 0,511 mm de desplazamiento y 144 MPa de pico con una malla, empotramiento idealizado y fuerza normal 1012 N; no es una verificación de fatiga, contacto ni convergencia.

La arandela inicial presentó un pico FEM de 284,7 MPa con malla nominal de 1,8 mm frente a fluencia supuesta de 310 MPa. Se agregó un refuerzo anular y no se detectaron interferencias de la arandela nueva con los demás componentes en 0, 3 y 6 mm. Un primer FEM de la arandela reforzada dio 69,2 MPa con malla nominal de 2,5 mm y apoyos idealizados. Las mallas son diferentes; falta verificar convergencia y contacto, por lo que la pieza todavía no está aprobada.

El catálogo de Festo incluye una curva de fuerza de retorno de la familia AEVU/AEVUZ: https://www.festo.com/media/catalog/203992_documentation.pdf. Los 60 N usados en la planilla siguen siendo una hipótesis y deben contrastarse con la posición real de trabajo y la curva; revisar también si el uso de los 999 N a 6 bar y el descuento del retorno son consistentes para evitar contarlo dos veces.

Quedan pendientes la confirmación del fabricante y de la cátedra, el modelo de contacto que relacione la deformación con la fuerza de agarre, fatiga a un millón de ciclos de las piezas y uniones, fuerza real de retorno del actuador, presión en el puerto, ajuste de precarga, tolerancias, planos de fabricación y despiece. La Parte 2 permanece fuera del alcance solicitado.
