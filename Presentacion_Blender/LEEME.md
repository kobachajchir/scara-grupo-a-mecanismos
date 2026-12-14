# Montajes para presentación — revisión completa con transparencia

Abrir `Montajes_Presentacion.blend`. Hay seis escenas con cuatro cámaras por escena:

1. `01_Conjunto_montado`: base, pilar, bridas, caja, carcasa cerrada con tapa, planetario interior y brida de salida.
2. `02_Gripper_sujetando`: gripper con la carga cilíndrica del Grupo A.
3. `03_Gripper_abierto`: gripper sin carga.
4. `04_Gripper_por_agarrar`: gripper abierto sobre la carga.
5. `05_Planetario_en_corte`: media carcasa, tapa y corona retiradas visualmente para mostrar el interior.
6. `06_Planetario_despiece`: piezas separadas para presentación.

## Imágenes finales

`Fotos_Transparentes/`: 24 PNG de 1400 × 1400 píxeles con canal alfa RGBA real. El suelo está oculto al render y el mundo es transparente. Luces y cámaras no son visibles. Las imágenes del gripper sujetando y por agarrar conservan la carga. `Fotos_Transparentes.zip` contiene solamente los PNG.

`Vista_general_transparentes.jpg` es una hoja de contacto para revisar las vistas; su patrón cuadriculado es únicamente una previsualización, no forma parte de los PNG finales. `Verificacion_transparencia.json` registra la comprobación del canal alfa.

`Entrega_Presentacion_Blender.zip` incluye el Blender actualizado, las 24 fotos transparentes, esta guía y la comprobación de transparencia. La carpeta `Fotos/` conserva renders de trabajo anteriores, con fondo: usar `Fotos_Transparentes/` para la presentación.

## Piezas y procedencia

Las mallas provienen directamente de los sólidos de Inventor, con tolerancia de facetado 0,003 cm y escala convertida a metros. Cada objeto conserva su origen en la propiedad `Archivo_CAD`. No se modelaron brazos ni eslabones.

Se incorporaron del ensamblaje `Caja_Planetaria.iam`: solar, corona interior, tres planetas, sus tres ejes, porta planetarios y eje solar. Se eliminó de la importación un planeta coincidente que el generador conserva también en su subensamble de pareja solar/planeta. Las posiciones relativas del tren de engranajes proceden del CAD original, reorientadas al eje vertical.

La tapa es la sección superior de `Carcasa.ipt`: se corrigió la orientación invertida del montaje inicial y se separó su malla a z = 98 mm locales para identificarla y desplazarla en el despiece. No se creó una tapa ficticia. La brida de salida procede de `Brida_Brazo.ipt`.

Base, tubo, bridas y caja reductora conservan sus posiciones relativas de los ensamblajes originales. Carcasa, eje de salida y brida de salida están posicionados para presentar el conjunto. No se han verificado ajustes, interferencias, restricciones o funcionamiento mecánico del montaje. Los cortes y desplazamientos del despiece son ilustrativos.

Algunas referencias de rodamientos comerciales de los ensamblajes originales no están resueltas en Inventor. No se sustituyeron por geometrías inventadas; el registro está en `geometria.json`.

El gripper procede de `gripper/Gripper_1M/Modelo_3D/Gripper_1_millon_Refuerzo_Experimental.iam`. Cerrado conserva la posición del ensamble; abierto y por agarrar son poses de presentación con carrera de 6 mm y desplazamiento lateral según cono de 12 grados. El resorte se representa mediante la envolvente CAD original. No es una simulación dinámica.

## Edición

Todos los objetos, materiales, luces y cámaras son editables. Blender MCP quedó instalado y conectado localmente al puerto 9876. El complemento comunitario usado es https://github.com/ahujasid/mcp-for-blender. Los archivos originales de Inventor no se sobrescribieron.

