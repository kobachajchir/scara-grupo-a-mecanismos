# Libro de láminas configurable

## Papel, orientación y escala

`page` se define por libro y se puede sobrescribir por hoja. Todas las medidas son mm.

```json
{"page":{"format":"A4","orientation":"portrait","margin_mm":10,"footer_mm":30,"notes_mm":22},
 "scales":[4,2,1,0.5,0.25,0.2,0.1]}
```

Formatos: A0-A5, Letter, Legal o `custom`. Para tamaño propio: `{"format":"custom","width_mm":230,"height_mm":330,"orientation":"portrait"}`. Orientación: portrait/vertical o landscape/horizontal. La orientación ordena las dimensiones menor/mayor. Escala numérica 0.5 significa 1:2. Las dimensiones de papel y del modelo son independientes.

Reservar márgenes, notas y rótulo antes de colocar vistas. No reducir una hoja A3 completa para obtener A4 con letras minúsculas. Dividir hojas si hace falta.

## Compositor PDF desde geometría extraída

`componer.py libro.json salida.pdf` necesita reportlab y Pillow. El JSON usa `project`, `date`, `source`, `author` confirmado, `projection`, `page`, `scales` y `sheets`.

Cada hoja: `code`, `title`, `kind` (`part`, `assembly`, `exploded`, `general`, `bom`), `render` opcional, `material`, `notes`, `mass_note`, `revision`, `status`. `views`: vistas con `title`, `bounds=[xmin,ymin,xmax,ymax]` en mm de modelo, `lines` con `a`, `b`, `hidden`, y `scale` opcional. Las cotas envolventes se consideran preliminares; el adaptador CAD debe aportar cotas funcionales antes de declarar fabricación.

`bom`: filas con `id`, `label`, `qty`. Las continuaciones preservan todas las filas y sus IDs. No combinar BOM y vistas en el mismo panel; usar hojas separadas. `render_cards` reemplaza las vistas por renders identificados con `code`, `title`, `render`; dividir fichas densas. `balloons` usa puntos normalizados del PNG original; `local_balloons` admite `anchor_mm` y `badge_mm` de hoja.

En vertical, vistas/BOM arriba y render abajo; en horizontal, vistas a la izquierda y render a la derecha. Una explosión puede usar la hoja entera y trasladar la BOM a otra. El compositor no extrae geometría ni valida trayectorias de desmontaje. Los desbordamientos de notas generan un error explícito.

## Adaptador nativo Inventor

Cargar `scripts/inventor_sheets.py` en el entorno MCP y llamar `build_document(app, config)`. Campos comunes: `project`, `date`, `source`, `author` opcional, `revision`, `status`, `projection`, `page`, `template` opcional. Usar rutas absolutas para `model`, `template` y los destinos `idw` y `pdf`. Para una revisión nueva, elegir otro destino IDW.

```json
{"project":"Proyecto","date":"2026-11-10","source":"Inventor / revisión A",
 "idw":"C:/salida/Planos.idw","pdf":"C:/salida/Planos.pdf",
 "page":{"format":"A4","orientation":"portrait"},
 "sheets":[{"code":"P-01","title":"Pieza","notes":["Completar tolerancias"],
   "views":[{"id":"Frente","model":"C:/modelos/Pieza.ipt","position_mm":[65,180],
     "scale":0.5,"eye":[0,-100,0],"up":[0,0,1],"dimensions":["x","y"]}]}]}
```

Las posiciones en mm se miden desde el extremo inferior izquierdo del papel. `eye` y `target` conservan las unidades de cámara de Inventor (cm). `up` es un vector unitario. `style` admite 32258 para líneas visibles, 32257 para ocultas y 32259 para sombreado. `design_view` selecciona una representación existente. Una hoja puede incluir vistas de varios IPT/IAM. Usar ID de vista único y un `label` con el código de la definición. `label_position_mm` permite colocar el epígrafe de la vista en el espacio reservado para esa pieza.

Cotas envolventes con `dimensions` (ejes x/y). La lista opcional `functional_dimensions` crea cotas asociativas con nombres de parámetros o entidades de una vista ortogonal. Ejemplo ilustrativo:

```json
[
  {"id":"espesor", "kind":"parameter", "name":"Espesor", "position_mm":[60,125]},
  {"id":"alojamiento", "kind":"diameter", "position_mm":[90,160],
   "geometry":[{"center_mm":[65,160], "radius_mm":8}]},
  {"id":"entre_ejes", "kind":"horizontal", "position_mm":[80,192],
   "geometry":[{"center_mm":[65,160], "radius_mm":8, "point":"center"},
               {"center_mm":[95,160], "radius_mm":6, "point":"center"}]}
]
```

Los selectores geométricos usan coordenadas proyectadas en la hoja a la escala de esa vista. Tomarlas de `DrawingCurveSegment.Geometry` en Inventor y convertir de cm a mm. Para una cota lineal (`horizontal`, `vertical` o `aligned`), seleccionar dos puntos. Se puede usar el centro de un círculo o el extremo de un tramo recto con `{"ends_mm":[[25,40],[30,40]], "end":0}`. Para `diameter` y `radius` se selecciona un arco o círculo por centro y radio, sin el campo `point`. Si coinciden varias curvas, elegir una vista en la que se distinga la entidad o acotar directamente en el IDW. Al reubicar o reescalar una vista, actualizar sus selectores proyectados. El registro guarda el valor nativo de Inventor.

Para un círculo visto frontalmente, usar `center_model_mm: [x,y,z]` y `diameter_model_mm` para seleccionar su proyección. Este localizador sigue a la escala y posición de la vista que se genera. La cota queda ligada a la curva de Inventor.

### Corte y captura

Crear el corte como otra vista con `id`, `section_of` (ID previo en la misma hoja), `position_mm`, `scale`, `section_name` y `section_axis` (`vertical` o `horizontal`). La posición del plano se puede indicar con una de estas opciones:

- `section_through_mm: [x,y,z]` pasa el corte por un punto del modelo. Con un alzado alineado al eje vertical y `section_axis: "horizontal"`, el plano pasa por la altura del punto.
- `section_line_mm: [[x1,y1],[x2,y2]]` describe los dos extremos explícitos en hoja. Si se omiten ambas opciones, el corte se centra en la vista padre.

`section_reverse: true` invierte el sentido de la sección nativa. `section_depth_mm` limita la profundidad del corte. `section_align: false` permite ubicar el corte fuera de la alineación con su vista padre para una composición más compacta.

Para obtener un PNG de Inventor, importar `capture_active_view` desde el mismo módulo con el modelo y la representación deseada ya activos. Recibe `app`, la ruta del PNG y, opcionalmente, `size_px` y `background_rgb`. La imagen usa la cámara activa.

`annotations`: `position_mm`, `text`, `size_mm`, `bold`. Una nota dimensional desde parámetros no es una cota asociativa. `table`: `position_mm`, `width_mm`, `row_mm`, `columns_mm`, `rows`. Repartir tablas largas entre hojas. `balloons`: `view`, `model_point_mm`, `position_mm`, `id`; son globos documentales con IDs de inventario, no una PartsList automática.

Crear primero derivados independientes para posiciones y explosiones. El adaptador documenta las rutas proporcionadas sin modificar los maestros, guarda IDW/PDF y `.audit.json`. Adjuntar los IPT/IAM referenciados al entregar. No confundir una vista sombreada o una animación cinemática con un análisis físico.
