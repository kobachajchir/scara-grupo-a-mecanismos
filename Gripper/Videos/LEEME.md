# Accionamiento del gripper en corte A-A

Abrir **Accionamiento_Gripper_Corte_AA.mp4**: 1920 × 1080, 24 fps, 12 segundos.
Incluye tres vistas simultáneas: conjunto, mecanismo y cámara del cilindro,
con cámaras fijas, colores por componente y valores de carrera, desplazamiento
radial y largo del resorte. El acercamiento neumático muestra en azul el gas
presurizado de la cámara anular del lado del vástago, debajo del pistón.
`Vista_Previa_Corte_AA.gif` ofrece una versión de menor resolución.

La secuencia muestra 2 segundos cerrado, 3 abriendo, 2 abierto, 3 cerrando y
2 cerrado. Las imágenes proceden del CAD real de Inventor 2027, con 61 posiciones
y tres vistas simultáneas. El cierre recorre esas posiciones en sentido inverso.
Los tiempos son ilustrativos: se trata de una demostración cinemática, sin
simulación transitoria de presión, caudal, contacto o fuerzas. El azul ocupa
toda la cámara disponible durante la alimentación y desaparece al descargar:
representa presión, sin un frente de llenado como el de un líquido. Las flechas
blancas indican el sentido de la acción sobre la cara inferior del pistón.

Se mantiene la carga del Grupo A: 3 kg y Ø87,5 mm. La carga queda apoyada en la
mesa durante toda la demostración; este video explica el accionamiento interno.
Con aire a 7 bar, el cilindro en tracción eleva vástago, tirante y ambos conos,
comprime el resorte y abre las mordazas. Al evacuar aire, el resorte provoca el
retorno y el cierre. La carrera axial útil es de 6 mm, con β = 12° y desplazamiento
radial máximo de 1,2753 mm por lado. El resorte pasa de 45 a 39 mm manteniendo
su asiento superior fijo en Z = 55 mm. La manguera y el racor del lado retirado
por el corte no aparecen en esta vista seccionada.

## Escena editable

Abrir `Corte_AA/Modelo/Accionamiento_Corte_AA.iam` en Inventor.
La representación `Corte_A_A` aplica el plano Y = 0. El parámetro
`Carrera_Apertura`, entre 0 y 6 mm, controla la regla iLogic
`Accionamiento_Corte_AA`; ejecutar la regla después de cambiar el parámetro.
El parámetro auxiliar `Aire_Presurizado` vale 1 para mostrar el gas en azul
y 0 para la cámara descargada; ejecutar la misma regla tras cambiarlo.
La región de gas está en `Corte_AA/Modelo/Aire_Camara_Vastago.ipt`, con altura
vinculada a la carrera y estructura BOM de referencia: no es una pieza física.
Se incluye el texto de esa regla en `Corte_AA/Accionamiento_Corte_AA.iLogicVb`.

El ensamblaje y el resorte de esta escena son independientes. El resto de las
piezas se referencia desde `../Parte 7 - Gripper/Modelo 3D/Compacto/`, dentro
de la carpeta consolidada `gripper`. Conservar esta estructura al trasladarla.
Los ensamblajes y los resortes maestros se comprobaron por SHA-256 y permanecen
sin cambios. Los colores son auxiliares para explicar el movimiento.

## Verificación y reproducción

- `Corte_AA/Verificacion_Cinematica.json`: posiciones nativas comprobadas a 0, 3 y 6 mm; largo real del resorte y asiento superior fijo.
- `Corte_AA/Verificacion_Camara_Aire.json`: límites y volumen real de la región anular, comprobados a 0, 3 y 6 mm. El comportamiento de simple efecto en tracción se contrastó con la [hoja FESTO del AEVUZ-50-25](https://ftp.festo.com/public/PNEUMATIC/SOFTWARE_SERVICE/DataSheet/EN_GB/157285.pdf).
- `Corte_AA/Verificacion_Video.json`: resolución, duración, número de fotogramas, SHA-256 y decodificación completa del MP4 sin errores.
- `Corte_AA/Escena_y_Procedencia.json`: piezas, transformaciones de base, plano de corte y huellas de los maestros.
- `Corte_AA/Fotogramas/`: imágenes nativas usadas, con índice 000 a 060.
- `Corte_AA/Fotogramas_Aire/`: conjunto con presión y acercamiento del cilindro tanto presurizado como descargado, para cada posición.
- `Version_Anterior/`: MP4 previo, sin la región de aire coloreada.
- `../Parte 7 - Gripper/Calculos/generador/video_corte_*.py`: creación, captura, composición y comprobación. Las etapas CAD se ejecutan mediante `modelar_mcp.py` con Inventor abierto; la etapa de composición utiliza Pillow y FFmpeg. El ejecutable de FFmpeg se instaló en una carpeta temporal del entorno y puede requerir ajustar su ruta en otro equipo. La creación inicial rechaza sobrescribir una escena existente.
- `CONTENIDO_VIDEO.csv`: inventario adicional de esta entrega. El inventario raíz de la copia anterior se conserva como registro de esa consolidación.

Para reproducir la revisión con aire, usar las etapas `video_corte_05_aire.py`
y `video_corte_06_componer_aire.py` después de las etapas iniciales. La etapa
03 compone la revisión anterior sin el acercamiento neumático.
