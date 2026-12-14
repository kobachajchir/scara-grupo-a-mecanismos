# Gripper del robot SCARA

Guía 7 del Proyecto Integrador · UNER · Grupo A  
Revisión conceptual R01 · 30 de noviembre de 2026

Empezá por [el informe de estado](01_Informe/Informe_de_estado_Gripper_SCARA_R01.pdf). Incluye el principio de funcionamiento, la lámina de conjunto, el predimensionamiento de los apartados A, B y C, la estimación de masa y los puntos pendientes de ingeniería.

## Contenido

| Carpeta | Entrega |
| --- | --- |
| `01_Informe` | Informe PDF con corte axial, lámina acotada y despiece. |
| `02_Modelos_3D` | FreeCAD y STEP en las posiciones cerrada y abierta. Escena Blender con seis vistas. GLB para visualización del estado cerrado. |
| `03_Renders` | Ensamble cerrado con pieza, apertura, corte A-A, despiece, alzado y planta inferior abierta. |
| `04_Calculos` | Planilla editable de predimensionamiento y lista de materiales con masa estimada por componente. |
| `05_Antecedentes` | Enunciado de la Guía 7 en PNG, memoria preliminar de la Guía 7 en DOCX y Markdown, memoria de Parte 2 y Excel dinámico de origen. |
| `06_Fuentes` | Parámetros y generadores de los sólidos, la escena, la planilla y el informe. |

## Uso de los modelos

- Los sólidos de FreeCAD están organizados por conjunto y pueden manipularse por componente. Las medidas que gobiernan el predimensionamiento viven en `parametros.json` y se aplican al regenerar. Varias cotas de detalle conceptual se definen en `generar_cad.py`.
- Los STEP se exportaron en milímetros. Incluyen el componente `R01` de referencia para representar la pieza del Grupo A. Ocultalo si querés ver el gripper solo.
- En Blender 5.3 las vistas se eligen con el selector de escenas. La vista abierta deja la carga fuera para mostrar los tres insertos. El corte y el despiece se incluyen como escenas de presentación. El GLB usa metros según glTF.
- Las mallas provienen de los sólidos CAD. Los materiales de presentación sirven para distinguir los conjuntos. Las roscas, el ajuste de precarga y los detalles internos del cilindro se representan de forma esquemática.

## Estado de la revisión

La geometría R01 traduce a CAD la propuesta de tres mordazas, los dos conos y el cierre por resorte. La estimación de 5,04 kg excluye la carga. El presupuesto previo de 2 kg abarcaba el gripper y el eje Z juntos. La integración requiere revisar masa, inercia y la interfaz real del robot. También quedan por cerrar diseño resistente, tolerancias, fatiga y operación neumática. Los archivos corresponden al predimensionamiento y a la revisión conceptual.

## Regeneración

Ejecutá desde la carpeta raíz del paquete. Las rutas a los ejecutables dependen de la instalación y el argumento `mallas_scara.json` indica un archivo intermedio fuera del paquete que podés ubicar donde te convenga.

```powershell
& 'C:\Program Files\FreeCAD 1.1\bin\python.exe' '.\06_Fuentes\generar_cad.py' '..\mallas_scara.json'
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --factory-startup --python-exit-code 1 -P '.\06_Fuentes\generar_blender.py' -- '..\mallas_scara.json'
node '.\06_Fuentes\generar_planilla.mjs'
python '.\06_Fuentes\generar_informe.py' '..\mallas_scara.json'
```

El generador de la planilla usa Node.js y `@oai/artifact-tool`. El informe usa Python con Pillow, ReportLab y las fuentes Segoe UI y Consolas de Windows.

[Catálogo de referencia del actuador Festo ADVU/AEVU](https://www.festo.com/media/pim/753/D15000100121753.pdf)

