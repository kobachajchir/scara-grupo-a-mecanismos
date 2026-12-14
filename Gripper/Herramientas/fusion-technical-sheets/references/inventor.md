# Adaptador de Inventor

Trabajar con el documento por ruta completa, no asumir que el activo es el maestro. Preferir herramientas MCP del servidor del usuario. Si no están expuestas, un cliente MCP stdio puede invocar su `execute_python`; no sustituirlo silenciosamente por otro CAD.

La API interna usa centímetros; la configuración del adaptador usa mm. `Documents.Add(12292, template, True)` crea un Drawing. Consultar la plantilla con `FileManager.GetTemplateFile(12292)`; no imponer una ruta de idioma/version de otra máquina.

`scripts/inventor_sheets.py` se carga dentro del entorno MCP y expone `build_document(app, config)`. La configuración se describe en `libro.md`. Conserva dimensiones de papel verificadas; guarda IDW y PDF. Las cámaras explícitas resuelven modelos con Z como eje vertical, aunque el Front View por defecto mire a otro plano.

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

Comprobar firmas en la versión instalada cuando haya diferencias. No acumular excepciones no probadas.
