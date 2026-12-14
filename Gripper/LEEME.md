# Gripper del robot SCARA - Grupo A

Esta carpeta reúne los modelos, planos, documentación, datos, cálculos, figuras,
animaciones, fuentes y herramientas del gripper. Se copiaron los archivos sin
mover ni modificar sus originales. Las versiones anteriores también se conservan.

## Abrir primero: revisión experimental más reciente

- **Modelo reforzado con propuesta de resorte comercial:** `Verificaciones/Revision_Refuerzo/Gripper_1L38065_V2.iam`.
- **Estado, hipótesis y pendientes:** `Verificaciones/Revision_Refuerzo/LEER_PRIMERO.md` y `Verificaciones/PLAN_CIERRE.md`.
- Los ensamblajes de la revisión reforzada tienen sus referencias detectadas dentro de esta carpeta; detalle en `Verificaciones/Revision_Refuerzo/Referencias_Inventor.json`.
- Esta propuesta no está aprobada para fabricación ni uso con carga. El resorte se representa mediante su envolvente; no tiene su geometría de espiras ni masa reales. Faltan verificaciones y validación de las hipótesis.

## Documentación de la versión compacta anterior

Los planos, memoria, planilla, videos y modelo compacto listados aquí corresponden a una revisión anterior y **no incorporan** las modificaciones de `Gripper_1L38065_V2.iam`.

- **Video del accionamiento en corte A-A:** [MP4 Full HD, 12 segundos](Videos/Accionamiento_Gripper_Corte_AA.mp4), con conjunto, mecanismo y cámara de aire presurizado en azul. [Alcance y modelo editable](Videos/LEEME.md).
- **Planos completos, 23 hojas A4 vertical:** [PDF](Parte%207%20-%20Gripper/Planos/Planos_Gripper_GrupoA_A4.pdf).
- **Modelo compacto cerrado:** `Parte 7 - Gripper/Modelo 3D/Gripper_GrupoA_Compacto.iam`.
- **Modelo compacto abierto:** `Parte 7 - Gripper/Modelo 3D/Gripper_GrupoA_Compacto_Abierto.iam`.
- **Planos nativos editables:** los dos archivos `Gripper_GrupoA_*_A4.idw` en `Parte 7 - Gripper/Planos/`.
- **Planilla del gripper:** `Parte 7 - Gripper/Calculos/Calculo_Gripper_GrupoA.xlsx`.
- **Memoria de la versión compacta:** `Parte 7 - Gripper/Memoria de Calculo/Memoria_Calculo_Gripper_GrupoA_Compacto.pdf`.
- **Animación:** `Parte 7 - Gripper/Modelo 3D/Compacto/Animacion/Animacion_Agarre_GrupoA.gif`.
- **Intercambio STEP:** `Parte 7 - Gripper/Modelo 3D/Gripper_GrupoA_Compacto.step`.

## Qué contiene

- `Parte 7 - Gripper/`: material completo de la Parte 7, con piezas IPT,
  ensamblajes IAM, IDW, STEP, PDF, XLSX, CSV, resultados JSON, scripts, figuras,
  capturas, animaciones, revisiones y paquetes ZIP anteriores.
- `Eje_z.ipt`: pieza original de soporte necesaria para los montajes con el eje Z.
- `Parte 2 - Diseño/`: Excel dinámico del Grupo A y memorias de referencia usadas
  para los datos del robot; no es una copia del robot completo.
- `Fuentes/`: Guía N°7 y teoría de resortes de Clase 5. El catálogo FESTO está en
  `Parte 7 - Gripper/Revision/Festo_AEVU_catalogo.pdf`.
- `Herramientas/fusion-technical-sheets/`: skill adaptada para Inventor y Fusion.
- `Videos/`: accionamiento en corte A-A, vista previa, capturas y escena Inventor independiente. El inventario adicional está en `Videos/CONTENIDO_VIDEO.csv`.
- `Verificaciones/`: revisión reforzada, comprobaciones FEM preliminares, evaluación del resorte, interferencias y consulta pendiente a la cátedra.
- `Versiones_origen/`: se conservaron por separado dos archivos de la carpeta de origen que difieren de los ya copiados aquí.
- `INVENTARIO_ACTUAL.csv`: inventario actualizado con tamaños y SHA-256. `CONTENIDO.csv` y `VERIFICACION_COPIA.json` son registros de una consolidación anterior.

## Uso y alcance

Mantener esta estructura de carpetas al trasladar el material: se preservó la
jerarquía original para las referencias relativas de Inventor. Los scripts y
algunos registros conservan rutas absolutas del entorno original; para regenerar
archivos en otra ubicación puede ser necesario adaptar esas rutas.

El modelo más reciente es el **reforzado V2 experimental**. Compacto, los archivos sin ese sufijo, `OldVersions/` y los contenidos de `Revision/` incluyen versiones previas, pruebas y material de trabajo.

Carga Grupo A: 3 kg y Ø87,5 mm. La V2 considera el resorte comercial Bordignon 1L38065 como candidato y una presión máxima de 7 bar; faltan confirmar sus condiciones de montaje, funcionamiento y vida útil. Los planos son preliminares y no representan la V2.

Se excluyeron dependencias instaladas (`node_modules`), caches de Python y enlaces
a carpetas externas. Se conservaron los generadores y sus archivos de entrada.
