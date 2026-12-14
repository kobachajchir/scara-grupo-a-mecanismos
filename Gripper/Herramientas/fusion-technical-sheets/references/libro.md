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

Cargar `scripts/inventor_sheets.py` en el entorno MCP y llamar `build_document(app, config)`. Campos comunes: `project`, `date`, `source`, `author` opcional, `revision`, `status`, `projection`, `page`; destinos `idw` y `pdf`. No sobrescribe un IDW existente: elegir revisión o reemplazar únicamente un resultado generado expresamente autorizado.

```json
{"project":"Proyecto","date":"2026-11-10","source":"Inventor / revisión A",
 "idw":"C:/salida/Planos.idw","pdf":"C:/salida/Planos.pdf",
 "page":{"format":"A4","orientation":"portrait"},
 "sheets":[{"code":"P-01","title":"Pieza","notes":["Completar tolerancias"],
   "views":[{"id":"Frente","model":"C:/modelos/Pieza.ipt","position_mm":[65,180],
     "scale":0.5,"eye":[0,-100,0],"up":[0,0,1],"dimensions":["x","y"]}]}]}
```

Posiciones: coordenadas de hoja. `eye`, `target`, `up`: orientación de cámara. `style`: 32258 visible, 32257 ocultas, 32259 sombreado. `design_view` selecciona una representación existente. Cotas `dimensions`: ejes x/y sobre extremos o cuadrantes reales; para círculos completos se genera un diámetro nativo sin repetirlo por eje. La auditoría registra `ModelValue`.

Corte: otra vista con `id`, `section_of` (ID previo en la misma hoja), `position_mm`, `scale`, `section_name` y `section_axis` vertical/horizontal. Para plano desplazado, usar `section_line_mm=[[x1,y1],[x2,y2]]` en coordenadas de hoja. El perfil pertenece a la vista, no a la hoja.

`annotations`: `position_mm`, `text`, `size_mm`, `bold`. Una nota dimensional desde parámetros no es una cota asociativa. `table`: `position_mm`, `width_mm`, `row_mm`, `columns_mm`, `rows`. Repartir tablas largas entre hojas. `balloons`: `view`, `model_point_mm`, `position_mm`, `id`; son globos documentales con IDs de inventario, no una PartsList automática.

Crear primero derivados independientes para posiciones y explosiones. El adaptador documenta las rutas proporcionadas sin modificar los maestros, guarda IDW/PDF y `.audit.json`. Adjuntar los IPT/IAM referenciados al entregar. No confundir una vista sombreada o una animación cinemática con un análisis físico.
