# Adaptador de Inventor

Identificar cada IPT/IAM por ruta completa y revisión. Usar las herramientas del servidor MCP de Inventor del usuario. Un servidor configurado por stdio se puede llamar desde un cliente MCP. Seleccionar el proyecto IPJ que resuelva los modelos y elegir la versión de Inventor que los pueda abrir.

La API interna usa centímetros; la configuración del adaptador usa mm. `Documents.Add(12292, template, True)` crea un Drawing. Consultar la plantilla con `FileManager.GetTemplateFile(12292)`; no imponer una ruta de idioma/version de otra máquina.

`scripts/inventor_sheets.py` expone `build_document(app, config)`. Usar una plantilla IDW métrica con estilo de cota del proyecto. Desde `execute_python`, añadir la ruta absoluta de `scripts/` al inicio de `sys.path`, importar `build_document` y pasar la instancia COM de Inventor expuesta por el servidor junto con el JSON cargado con `json.loads`. El [contrato del libro](libro.md#adaptador-nativo-inventor) define los campos. Las cámaras explícitas permiten fijar Z vertical aunque la vista frontal predeterminada del modelo tenga otra orientación.

## Láminas A4, piezas y figuras para el informe

1. Preparar el índice por código, revisión, modelo nativo y cantidad. Identificar fabricados, comerciales y elementos de referencia. Un tornillo normalizado o un actuador comercial se identifica por norma/modelo. Un tornillo mecanizado o un adaptador propio lleva su plano.
2. Usar A4 horizontal para eslabones afines cuando sus vistas y cotas entren juntas. Reservar un área por referencia y rotularla con su código y material. Incluir vistas ortogonales que muestren alojamientos, asientos, patrones de agujeros, espesores y las separaciones entre ejes que correspondan. Si el conjunto necesita otra escala, declararla en su vista. Usar un A4 adicional cuando las cotas o los detalles deban competir por el mismo espacio.
3. Priorizar cotas nativas. Recuperar solo parámetros funcionales con `GetRetrievableDimensions` y `Retrieve`. Para cuerpos sin esos parámetros, crear cotas asociativas sobre curvas proyectadas. Usar las notas nativas de agujero y rosca para las operaciones que necesiten diámetro, profundidad, avellanado, rosca o cantidad. Completar manualmente en IDW las operaciones que el adaptador no parametriza. Las envolventes sirven para documentar tamaño general.
4. Para una sección transversal del mecanismo, orientar el alzado con Z vertical. Pasar una línea horizontal por la altura CAD de la interfaz que se quiere mostrar. Señalar en el alzado el corte y el sentido de observación. Colocar la sección de planta junto al alzado y, si ayuda a leer el mecanismo, acotar la separación entre mordazas y las interfaces visibles. Si se necesita mostrar solo una parte del ensamble, limitar la profundidad de sección o crear un detalle desde la sección. Identificar cada estado de apertura con su posición real en el modelo.
5. Para figuras PNG, preparar en Inventor una vista isométrica o de corte con su representación y cámara. `capture_active_view(app, salida_png)` exporta la vista activa con fondo blanco. Activar previamente el documento por ruta. Para un corte 3D usar una representación de corte guardada o un ensamble documental de la misma revisión. En el informe, identificar las piezas y superponer las medidas obtenidas del CAD donde se lean con claridad. Referenciar los planos acotados para las dimensiones restantes. Añadir flechas de fuerza solo cuando las requiera el diagrama, utilizando la convención del cálculo.

## Operaciones nativas

- `Sheets.Add(9997,10243,name)` es A4 vertical. Para medidas propias usar tamaño 9986 y Width/Height en cm. A0..A4: 9993..9997; orientación horizontal 10242, vertical 10243. No confundir tamaño de hoja y escala de vista.
- `DrawingViews.AddBaseView(model,position,scale,10763,style,'',camera,options)` usa cámara arbitraria. Estilo 32258: líneas visibles, 32257: ocultas, 32259: sombreado.
- El corte pertenece a `parentView.Sketches.Add()`, no a `sheet.Sketches`. Transformar la línea desde coordenadas de hoja con `SheetToSketchSpace` antes de `AddSectionView`.
- Cotas: `Sheet.CreateGeometryIntent` sobre `DrawingCurve` y `GeneralDimensions.AddLinear`. No escribir un valor como si fuera una cota asociativa ni corregirlo con texto sobrescrito. Verificar el `ModelValue` de las cotas creadas.
- En círculos usar los puntos de cuadrante de `PointIntentEnum`; un `Point2d` puede resolverse al centro al crear una cota. En arcos recortados, aceptar solo cuadrantes dentro de StartAngle/SweepAngle del segmento visible. `drawing_dimensions.py` comprueba que el valor asociativo por la escala coincida con la distancia proyectada; no suprimir esa comprobación para ocultar una cota incorrecta.
- Si un contorno spline no permite obtener su envolvente con los extremos analíticos disponibles, aportar dimensiones funcionales desde parámetros identificados o acotar entidades concretas. No presentar como envolvente una distancia parcial ni sobrescribir el valor nativo. Las etiquetas de escala generadas como notas deben regenerarse al modificar las escalas manualmente.
- El resorte, cilindro y demás piezas comerciales pueden estar simplificados. Diferenciar catálogo, masa asignada, geometría medida y dato calculado.
- Explosiones: preferir Presentation IPN si está disponible; se admite un IAM documental separado con ocurrencias trasladadas y ancladas, sin restricciones que arrastren el maestro. Guardar offsets y pertenencia a grupos; no afirmar una secuencia de desmontaje si no se verificó.
- Inventor puede bloquear SaveAs con un aviso de proyecto activo. Guardar dentro de alcance autorizado, registrar el proyecto activo y restaurar `SilentOperation` tras terminar, incluso al fallar. Nunca cerrar sin guardar trabajo ajeno.

## Fuentes oficiales de API

- https://help.autodesk.com/cloudhelp/2026/ENU/Inventor-API/files/Sheets_Add.htm
- https://help.autodesk.com/cloudhelp/2026/ENU/Inventor-API/files/DrawingViews_AddBaseView.htm
- https://help.autodesk.com/cloudhelp/2026/ENU/Inventor-API/files/DrawingViews_AddSectionView.htm
- https://help.autodesk.com/cloudhelp/2026/ENU/Inventor-API/files/GeneralDimensions_AddLinear.htm
- https://help.autodesk.com/cloudhelp/2026/ENU/Inventor-API/files/GeneralDimensions_GetRetrievableDimensions.htm
- https://help.autodesk.com/cloudhelp/2026/ENU/Inventor-API/files/Camera_SaveAsBitmap.htm

Comprobar firmas en la versión instalada cuando haya diferencias. No acumular excepciones no probadas.
