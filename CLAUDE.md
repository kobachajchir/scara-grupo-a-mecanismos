# Continuidad del proyecto SCARA RRPR · Grupo A

Trabajá en español rioplatense. La carpeta reúne el informe, los cálculos, el CAD, los planos y la presentación. Esta copia pública de GitHub está autorizada para el traspaso. Cualquier otra publicación o envío requiere autorización del usuario.

## Primera sesión en otra PC

1. Leé [Continuidad/INSTALAR.md](Continuidad/INSTALAR.md). Identificá la raíz del clon y las herramientas ya instaladas. Ejecutá el instalador local indicado y prepará Inventor MCP. Si la PC tiene Blender, instalá las dos variantes con uv según el instructivo. Si también tiene Fusion, habilitá su servidor. Conservá el puerto de cada app y usá solo un add-on de Blender por vez. Conservá las configuraciones personales existentes.
2. Distinguí instalación del servidor, registro en Claude y respuesta de la aplicación. Para el control de instalación solicitado, usá las consultas de solo lectura del instructivo. Informá la versión recibida y los componentes que requieran activación, licencia o intervención manual.
3. Leé [LEEME](Informe_Unificado/LEEME.md), [estado de referencia](Informe_Unificado/ESTADO_ACTUAL_PROYECTO.md), [traspaso técnico](Informe_Unificado/TRASPASO_PROYECTO.md) y [pendientes de Inventor](Informe_Unificado/PENDIENTES_INVENTOR.md). El estado prevalece sobre el traspaso anterior donde se contradicen. Consultá también el [índice de planos](Informe_Unificado/planos/00_Indice_de_planos.txt) y los archivos R03 para el trabajo posterior.
4. La instalación no reescribe ni recompila el proyecto. Esperá el próximo pedido de diseño antes de editar CAD, planos, cálculos o informe.

## Al retomar el trabajo

- Conservá los ensamblajes y piezas maestros. Confirmá revisión y referencias con el informe unificado antes de escoger CAD o planilla. Para el gripper, usá la revisión citada en el informe.
- Usá `fusion-technical-sheets` para las láminas, `inventor-modeling` para CAD y `inventor-din-parts` para piezas normalizadas. Cotá las piezas que fabrica el Grupo A y agrupá hojas afines mientras sigan legibles. Conservá IDW asociativo y PDF.
- En Claude, las herramientas de Inventor están bajo el servidor `scara-inventor`. Conectá primero y trabajá sobre la ruta y documento correctos. Las herramientas MCP de geometría usan milímetros. La API COM directa usa centímetros para longitudes. Consultá los scripts y las referencias de la skill antes de modelar.
- Editá `Informe_Unificado/tex/*.tex.in` y las fuentes de cálculo que correspondan. `tex/salida/` contiene archivos generados. Mantené hipótesis, unidades, procedencia, revisión y pendientes documentados.
- Usá las skills de Blender de escena, iluminación, render y exportación cuando trabajes con la presentación. Conservá las escenas editables y las referencias a los CAD de origen.
- Corré pruebas, simulaciones, revisión visual o regeneración de entregables cuando el usuario lo pida o una instrucción del proyecto lo requiera. Al informar resultados, distinguí archivos disponibles, referencias resueltas y verificación efectivamente realizada.
- Escribí commits que expliquen el cambio, para quién y por qué. Mantené los binarios en Git LFS.
