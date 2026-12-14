---
name: fusion-technical-sheets
description: Crear planos técnicos, cortes y renders de piezas y ensambles desde geometría nativa de Autodesk Inventor o Fusion. Admite láminas A4 con rótulo, vistas acotadas, agrupación de piezas, despieces y BOM.
---

# Láminas técnicas desde CAD

Usar la geometría nativa identificada por documento/ID/revisión. Comprobar primero si ya existe una captura documental y qué cambios tuvo el maestro. La autorización para documentar no implica modificar el diseño ni ejecutar análisis mecánicos.

## Composición

El formato, orientación y medidas son configurables por libro y por hoja. Admitir A0-A5, Letter, Legal y dimensiones personalizadas en mm. Conservar A3 horizontal como valor predeterminado de compatibilidad; el pedido explícito del usuario tiene prioridad. Para A4 vertical, apilar paneles o separar hojas; no reducir una composición A3 completa hasta volver ilegibles los textos.

Configurar `page` con `format`, `orientation`, `width_mm`, `height_mm`, `margin_mm`, `footer_mm` y `notes_mm`; las dos dimensiones solo son necesarias para formato `custom`. Las escalas se eligen entre `scales` o mediante `scale` por vista. Ver [libro.md](references/libro.md) para el contrato completo.

Milímetros, fondo blanco y líneas negras; acento discreto en títulos. En horizontal, preferir planos a la izquierda y 3D a la derecha. En vertical, preferir planos arriba y 3D abajo, o vistas en hojas separadas. Reservar cajas disjuntas de contenido antes de insertar geometría.

Reservar una franja inferior independiente antes de colocar geometría:

- En horizontal, notas a la izquierda y rótulo a la derecha. En vertical, notas encima del rótulo, con contenedores independientes y ajuste de líneas.
- Rótulo sin notas superpuestas: código, título, revisión, fecha, material/proceso, unidades, escala por vista, hoja/total y estado documental.
- Separar contenedores mediante marco común o una franja libre de al menos 4 mm. Texto normal y cotas de al menos 2,5 mm. No reducir indefinidamente para encajar: dividir hojas.

### Visibilidad del modelo3D y del despiece

Ajustar la escala visual del render para que la geometría ocupe bien el espacio disponible y sus elementos se distingan. Recortar márgenes transparentes o vacíos antes de encajar la imagen; aumentar resolución no compensa mostrar una pieza diminuta. La escala de presentación del3D es independiente de la escala métrica de las vistas acotadas.

No imponer un reparto rígido50/50. Un despiece puede ocupar más de media hoja y tomar espacio libre de otras zonas, siempre que no se superponga a planos, cotas, textos, notas o rótulo. Reservar cajas de contenido disjuntas; mover laBOM a una columna más estrecha o a otra hoja si hace falta ampliar la explosión.

Priorizar perspectiva isométrica u otro ángulo oblicuo que muestre profundidad y relaciones de montaje. No presentar por defecto las piezas como una hilera plana de objetos uno junto al otro. Mantener orientaciones y relaciones espaciales del ensamble y separar componentes por ejes de montaje conocidos; identificar como documental cualquier desplazamiento de visualización no validado como trayectoria de desmontaje.

Los tornillos, insertos y rodamientos deben seguir siendo identificables. Si una pieza pequeña queda demasiado chica junto a la carcasa, generar un detalle ampliado o una hoja/tramo adicional, indicando que tiene otra escala visual; no agrandar solo esa pieza dentro del mismo ensamble sin avisar. Los globos deben quedar fuera de la geometría, con líderes claros.

El rótulo admite autor/dibujante confirmado por el usuario. Para las láminas deAutoFinalRobo2, incluir **Koba Chajchir** como responsable de documentación; esto no implica firma de aprobación o fabricación. En otros proyectos usar el nombre aportado, sin reutilizar automáticamente esta autoría.

La lámina de referencia define composición, no autoría, normas, ajustes, masa, datos o institución. No copiar esos campos de un tercero.

## Modos

**Conjunto:** vista armada 3D y plano general; BOM vinculada a códigos. Separar BOM larga en hojas. Identificar comerciales por modelo/norma conocida; agrupar una ocurrencia comercial formada por varios sólidos como una sola pieza.

**Ficha visual de conjuntos:** cuando se pida, reemplazar la zona de planos por renders de los subconjuntos con códigos/títulos, manteniendo el conjunto completo grande al otro lado. Dividir en varias fichas cuando haya demasiados grupos; distinguir los conjuntos del brazo de los conjuntos del vehículo. Esta ficha no reemplaza los planos de piezas pendientes.

**Pieza:** identificar cada definición fabricada por código y revisión, con cantidad y conjuntos donde aparece. Agrupar piezas afines cuando se pida ahorrar hojas. Dar a cada pieza un panel propio con las vistas que requiere su geometría, proyección declarada, cotas desde referencias funcionales y escala por vista. Usar una isométrica cuando ayude a leer la forma o el montaje. Dar hoja propia a una pieza que necesite más espacio para sus cotas y secciones. Marcar “preliminar, acotado funcional pendiente” cuando solo haya cotas envolventes.

**Explosión:** derivado independiente del maestro, preferentemente isométrico, grande y legible. Para desmontaje real, desplazamientos sobre ejes de montaje y líneas de recorrido. Un catálogo alineado solo se utiliza cuando el usuario lo pide; si reubica piezas laterales, rotular “despiece lineal de inventario, no secuencia de desmontaje”. Dividir los conjuntos densos en tramos/detalles; no ocultar tornillería ni confundir cantidad con sólidos internos. Globos y BOM deben compartir identificadores.

## Obtención geométrica

**Inventor:** leer [inventor.md](references/inventor.md). Usar el servidor MCP y su acceso a la API COM. `scripts/inventor_sheets.py` genera IDW y PDF, con vistas asociativas, cotas envolventes y funcionales, secciones nativas y vistas sombreadas. La captura PNG usa la vista activa de Inventor. Conservar los IPT/IAM maestros y crear derivados independientes para explosión, cortes 3D o posiciones documentales.

**Fusion:** conservar el flujo de extracción CAD disponible; no enviar llamadas de la API de Inventor a Fusion. El compositor PDF es común a ambos adaptadores.

Preferir Drawing asociativo nativo si las herramientas disponibles lo permiten. Si no, conservar una fuente vectorial reproducible derivada de aristas BRep y documentar que no es un Drawing nativo asociativo. Para isométricas usar render del sólido real, nunca generación de imagen por IA.

Las cotas salen de geometría nativa o parámetros, no de píxeles. Si se usa una malla para visibilidad, declarar tolerancia y limitación. Las aristasBRep no incluyen todas las siluetas: generar también los contornos aparentes de cilindros y superficies curvas para no dejar vistas abiertas. Diferenciar contornos visibles, ocultos y ejes. Diámetros de superficies cilíndricas no equivalen a cantidad de agujeros: no contar caras como perforaciones. Mostrar escala exacta de las vistas medidas; la isométrica puede estar “sin escala”.

No asignar tolerancias ISO, ajusteH7, propiedades FDM, infill o aprobación de fabricación sin evidencia. “Masa CAD” debe incluir método/densidad y no se rotula masa real.

**Cortes y estados:** un corte debe definir plano y sentido, llevar identificador y distinguir superficies seccionadas. En Inventor usar `DrawingView.Sketches` y `AddSectionView`; una captura recortada no sustituye el corte nativo. Para funcionamiento, identificar carrera, separación, estado abierto/cerrado y posición de la carga; no confundir una imagen con una simulación de esfuerzos o de neumática. Mantener coherentes las referencias y evitar una carga duplicada dentro de un subensamble y otra externa.

## Flujo y entrega

1. Leer referencia y restricciones locales. Inventariar fabricados/comerciales y establecer códigos persistentes.
2. Capturar geometría y procedencia; excluir referencias ajenas al alcance aunque estén ocultas. No mover el maestro para explotar.
3. Producir láminas y fuentes editables. Relacionar en el índice cada pieza de fabricación propia con su plano y cada figura del informe con su modelo y revisión. En fotos y renders, usar cotas de CAD para las medidas visibles y un código de plano para las cotas que necesiten vistas adicionales. El compositor opcional `scripts/componer.py` usa vistas vectoriales y renders previamente extraídos.
4. Entregar PDF, índice/BOM y fuentes, indicando qué hojas están completas y qué cotas/interfaces faltan. Las revisiones gráficas o técnicas se ejecutan según la autorización del usuario; no iniciar tests, FEA o comprobaciones físicas por aplicar esta skill.

Cuando se autorice la revisión del PDF, comprobar tamaño físico, escala, cotas, cortes y legibilidad al 100 %. Si la BOM o las notas desbordan, darles continuidad en otra hoja. Conservar las rutas fuente, la revisión, la configuración y los límites del acotado.

La guía de campos del libro está en `references/libro.md`. Esta skill no exige una aprobación intermedia para producir la primera tanda autorizada.
