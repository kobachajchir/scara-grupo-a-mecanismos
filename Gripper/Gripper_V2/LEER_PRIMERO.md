# Gripper Grupo A — revisión V2 y objetivo de 1.000.000 de ciclos

## Archivos principales

- `Informe/Informe_Gripper_V2_1_millon_ciclos.pdf`: memoria preliminar, hipótesis, cálculos, resultados y pendientes.
- `Calculos/Calculo_Gripper_V2.xlsx`: planilla paramétrica; hoja `1 millon ciclos` compara el resorte de la V2 con una alternativa de catálogo.
- `Modelo_3D/Gripper_1L38065_V2.iam`: ensamblaje actual con sus 30 archivos referenciados copiados y vinculados a esta carpeta. Conserva el resorte 1L38065 como envolvente de espacio; no representa el candidato 1L51090 ni su masa real.
- `Verificaciones/`: resultados preliminares de interferencia y FEM, referidos a la geometría V2 existente. No equivalen a una verificación de la alternativa 1L51090.
- `Referencias/`: notas de selección comercial y consulta preparada para la cátedra. Algunas notas anteriores mencionan 10.000 ciclos: el requisito actualizado es 1.000.000.

## Estado del cálculo

La V2 con 1L38065 supera el umbral de deflexión de larga duración en el escenario de tolerancias estudiado. El resorte comercial 1L51090 tiene margen frente a ese umbral y arroja 6,87 bar de presión calculada bajo las hipótesis indicadas, pero deja solo 0,13 bar de margen y necesita rediseño del alojamiento. El catálogo proporciona un dato estadístico de vida para la serie, no una garantía individual.

Se requiere ajustar y medir la precarga para garantizar el apriete previsto; un montaje de longitud fija puede dar una fuerza inferior a la necesaria. Quedan pendientes vida y retorno del actuador, fatiga y uniones del conjunto, tolerancias, prueba de presión efectiva, planos y modelo del resorte alternativo. El diseño no está aprobado para fabricación ni uso con carga.

Los planos y videos existentes en las carpetas de la versión compacta no reflejan la nueva alternativa. La memoria editable DOCX aún no fue generada; el informe disponible es el PDF.
