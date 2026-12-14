# Planos del gripper - Grupo A

Formato A4 vertical, 210 × 297 mm. Revisión documental C. Todas las vistas proceden de geometría nativa de Inventor 2027. Los maestros de diseño y el resorte no se modificaron para obtener los planos.

- `Planos_Gripper_GrupoA_A4.pdf`: libro de 23 hojas para consulta e impresión al 100 %.
- `Gripper_GrupoA_Conjunto_A4.idw` y su PDF: siete hojas de conjunto, vistas generales, ensamble completo, corte A-A, explosión, lista de piezas y estados abierto antes de tomar / carga tomada.
- `Gripper_GrupoA_Piezas_A4.idw` y su PDF: dieciséis hojas de definiciones fabricadas y resorte montado.
- `Lista_Piezas.csv`: inventario del conjunto, cantidades por definición y materiales/masas CAD.
- `libro_conjunto.json` y `libro_piezas.json`: configuración editable de papel, posiciones, escalas, cámaras y anotaciones.
- `*.audit.json` y `Verificacion_Entrega.json`: tamaño real de papel, escalas, asociación de cotas y control de referencias de diseño.
- `Derivados/`: ensamblajes documentales independientes para carga tomada, abierto antes de tomar y despiece. Sus piezas dependen de `../Modelo 3D/Compacto/`; conservar la estructura de carpetas del paquete.

La explosión es documental, no una secuencia de desmontaje verificada. Los globos conservan las posiciones de la lista de piezas. El cilindro comercial AEVUZ-50-25 está representado por cuerpo y móvil separados; ambos corresponden a una sola unidad comercial. La carga de 3 kg y Ø87,5 mm aparece en las vistas de funcionamiento, pero no integra la lista del gripper.

Las cotas envolventes son asociativas a la geometría. El resorte helicoidal se documenta con sus medidas nominales en notas, sin inferir cotas automáticas desde su silueta spline. Las notas dimensionales funcionales se identifican como notas; no sustituyen todas las cotas necesarias para fabricación. Estas hojas son preliminares: faltan tolerancias, ajustes, acabados y definición completa de roscas/operaciones. No se atribuye aprobación de fabricación. El resorte sigue siendo el calculado a medida (d7, D60, Na3, L0=62 mm), pendiente de seleccionar una referencia de catálogo y actualizar el diseño si corresponde.

La skill adaptada se mantiene en `D:\MCPs y Skills\fusion-technical-sheets` y también en `.agents/skills/fusion-technical-sheets` del proyecto. Admite Inventor y Fusion, formatos A0-A5, Letter/Legal, medidas personalizadas, orientación, márgenes y escalas por vista. El nombre original se conserva para mantener las invocaciones existentes.
