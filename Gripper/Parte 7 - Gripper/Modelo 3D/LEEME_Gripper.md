# Gripper del robot SCARA Grupo A

## Revisión vigente: compacto de aluminio

Abrir **Gripper_GrupoA_Compacto.iam**. Leer [las instrucciones de la revisión compacta](Compacto/LEEME_Compacto.md). Tiene brazos más cortos, estructura de aluminio, zapatas de acero, racor y manguera de aire. Mantiene la carga Grupo A de 3 kg y Ø87,5 mm. Su masa es 2,7996 kg sin carga. La animación del ciclo completo está en `Compacto/Animacion/Animacion_Agarre_GrupoA.gif` y la escena nativa en `Animacion_Agarre_GrupoA.iam`.

La memoria vigente es `../Memoria de Calculo/Memoria_Calculo_Gripper_GrupoA_Compacto.pdf`. La planilla ya contiene la revisión compacta. Los archivos y resultados descritos a continuación corresponden a la versión histórica de brazos largos.

Modelo creado y comprobado mediante el servidor MCP local con Autodesk Inventor 2027 el 10/11/2026.

## Abrir el modelo

- `Gripper_GrupoA.iam`: conjunto principal cerrado, 59 ocurrencias contando la carga de referencia.
- `Gripper_GrupoA_Abierto.iam`: conjunto guardado con 12 mm de apertura axial y resorte comprimido.
- `Montaje_Gripper_Eje_Z.iam`: comprobación de la interfaz con el archivo original `Eje_z.ipt`, sin modificarlo.
- `Gripper_GrupoA.step`: geometría de intercambio del conjunto cerrado.
- Representaciones de vista: `Isometrica` y `Corte_A_A`.
- Imágenes: carpeta `Capturas/`.

Mantener los archivos `.ipt` junto a los conjuntos `.iam` para que Inventor resuelva sus referencias. Los conjuntos abiertos y cerrados usan archivos distintos para representar la longitud del resorte.

## Movimiento

En el conjunto principal, abrir Administrar → Parámetros y cambiar `Carrera_Apertura` entre 0 y 12 mm. Las restricciones trasladan los conos, tirante, arandela y vástago, y desplazan las mordazas ±2,550679 mm a carrera completa.

La regla iLogic `Movimiento_del_gripper` sincroniza la longitud del resorte y limita ese intervalo. También está incluida como archivo de texto `Movimiento_Gripper.iLogicVb`. Puede ejecutarse desde el navegador de iLogic si se deshabilitó su ejecución automática.

Los parámetros geométricos de las piezas son una publicación de la hoja `Parametros` de la planilla. No se creó un vínculo Excel activo: los cambios estructurales de la planilla requieren volver a publicar las cotas y revisar las operaciones y restricciones afectadas. La apertura es el parámetro de movimiento implementado y verificado en el conjunto.

## Datos finales

| Dato | Valor |
|---|---:|
| Carga Grupo A | 3 kg |
| Diámetro | 87,5 mm |
| Densidad | 7,83 g/cm³ |
| Altura de la carga | 63,716734 mm |
| Ángulo de cuña | 12° |
| Carrera útil limitada | 12 mm |
| Apertura radial por mordaza | 2,550679 mm |
| Apriete instalado por mordaza | 965,35 N |
| Resorte d / D / Na | 6,5 mm / 40 mm / 11,5 |
| Longitud libre / cerrada / abierta | 130 / 104,092872 / 92,092872 mm |
| Precarga / fuerza máxima | 616,56 / 902,14 N |
| Presión mínima estimada | 6,083 bar |
| Regulación de diseño | 7 bar con alimentación suficiente |
| Masa del gripper sin carga | aproximadamente 5,317 kg |
| Masa eje Z más gripper | aproximadamente 5,935 kg |

La carga usa el material local `Acero_Carga_GrupoA_7_83` con densidad física de 7,83 g/cm³. Sus 3 kg se obtienen de geometría y material, sin sobrescribir la masa.

## Comprobaciones y alcance

`verificacion_movimiento.json` registra cero interferencias entre las piezas funcionales en 0, 3, 6, 9 y 12 mm de carrera, con el resorte ajustado en cada posición.

`interferencias_con_tornilleria.json` distingue 28 solapes de roscas simplificadas. No quedan choques no previstos. Los cilindros de tornillo representan el diámetro mayor y los taladros roscados el diámetro menor; no se modelaron hélices de rosca.

`verificacion_montaje_eje_Z.json` registra cero interferencias entre el gripper y el eje Z. La brida Ø50 × 10 mm queda capturada entre el adaptador y su tapa. El robot original se preservó; el archivo `Robot_GrupoA.iam` inspeccionado no incluye el eje Z.

El cuerpo del actuador es una envolvente simplificada con cotas del catálogo FESTO, cámara y conjunto móvil separados; no es el CAD oficial del fabricante. Sus masas se asignan según el catálogo. La hélice del resorte es una representación nativa equivalente y su masa se asigna por longitud teórica de alambre. La especificación del resorte exige extremos cerrados y amolados. La verificación de resortes incluida es analítica, no una sesión del Generador de Design Accelerator.

Las mordazas y conos se especifican en SAE 1045; el material genérico de acero del CAD sirve para la masa. Soporte y guías usan aluminio 6061. La memoria usa fluencia SAE 1045 de 310 MPa; no se ejecutó FEM. Quedan por cerrar tolerancias, ajustes y comprobaciones locales para fabricación.

La masa supera el supuesto de 2 kg de la Parte 2. El agarre de la carga del Grupo A queda comprobado bajo las hipótesis de la memoria; las partes previas del robot requieren revisión con esta masa. La aceleración Z y la interpretación de los conos deben confirmarse con la cátedra.

## Cálculos

La memoria final está en `../Memoria de Calculo/Memoria_Calculo_Gripper_GrupoA.pdf`. La planilla actualizada está en `../Calculos/Calculo_Gripper_GrupoA.xlsx`; la versión anterior quedó en `../Revision/Calculo_Gripper_GrupoA_v1_previo_CAD.xlsx`.

Se corrigió un conflicto del archivo heredado: Excel no distingue mayúsculas en nombres, por lo que `n_mord` y `N_mord` colisionaban. El número de mordazas ahora se llama `num_mordazas`. Los resultados finales se contrastaron con un cálculo independiente.
