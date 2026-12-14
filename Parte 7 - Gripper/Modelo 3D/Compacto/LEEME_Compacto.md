# Revisión compacta - Grupo A

Abrir `../Gripper_GrupoA_Compacto.iam` en Inventor 2027. Esta es la revisión vigente; los archivos sin el sufijo Compacto pertenecen a la versión anterior de brazos largos.

- Carga: 3 kg, Ø87,5 mm, densidad 7,83 g/cm³, altura 63,717 mm. Se agarra el tercio superior, 21,239 mm.
- Cuerpo, dedos, guías y tapas: aluminio 6061-T6. Zapatas de contacto, lengüetas y conos: acero. Mantener las zapatas secas y lubricar los conos.
- Dedo de sección 60 × 12 mm. Brazo conservador de flexión 83,819 mm, antes 144,912 mm. Radio de raíz R2.
- Resorte Si-Cr: d7 / D60 / Na3, cinco espiras totales, L0=62, Lcerrado=45, Labierto=39, Lbloque=35 mm; k=36,358 N/mm. Guía incluida para centrar.
- Normalmente cerrada. El aire retrae el vástago del AEVUZ y abre; el resorte tira del tirante y cierra al descargar el aire.
- Carrera axial útil: 6 mm, limitada por tope. Apertura radial: 1,275 mm por lado. Juego diametral abierto: 2,551 mm.
- Racor G1/8 y manguera PU 6 × 4 mm, curva R24 mm. El puerto alimenta el lado del vástago. Regulación adoptada: 7 bar; mínimo teórico 5,666 bar.
- Apriete: 967,735 N por mordaza. Masa CAD sin carga: 2,7996 kg; con eje Z: 3,4176 kg. Revisar el presupuesto de masa de Parte 2.

## Archivos y movimiento

- `../Gripper_GrupoA_Compacto.iam`: posición cerrada, 63 ocurrencias contando la carga de referencia.
- `../Gripper_GrupoA_Compacto_Abierto.iam`: posición abierta, resorte en archivo independiente.
- `../Gripper_GrupoA_Compacto.step`: intercambio geométrico.
- `../Montaje_Compacto_Eje_Z.iam`: interfaz sobre el eje original, sin modificarlo.
- `../Animacion_Agarre_GrupoA.iam`: escena de demostración guardada con carga elevada.
- `Animacion/Animacion_Agarre_GrupoA.gif`: ciclo completo reproducible sin Inventor.
- `Capturas/`: vistas isométrica, lateral, frontal y cortes cerrado/abierto.

En el ensamblaje principal, cambiar el parámetro `Carrera_Apertura` entre 0 y 6 mm y ejecutar la regla iLogic `Movimiento_Compacto`. La regla coordina cuñas, tirante, dedos, tornillos móviles y resorte. En la copia abierta el resorte tiene archivo independiente para no alterar la posición cerrada. `Movimiento_Compacto.iLogicVb` conserva la regla para consulta.

Las vistas guardadas son `Isometrica`, `Lateral`, `Frontal`, `Corte_A_A` y `Animacion_SinCarga`. Esta última oculta la carga interna para que la escena de animación utilice una sola carga externa. La animación es cinemática, con tiempos ilustrativos; no simula caudal, fuerzas ni deformaciones. Sus fotogramas provienen del CAD y sus posiciones están en `Animacion/timeline.json`.

## Evidencia y límites

`Verificacion_Compacto.json`: cinco posiciones sin interferencias inesperadas. Los 26 pares de solapes de roscas se deben a tornillos con diámetro mayor y taladros piloto; no son una comprobación resistente de la unión. `Verificacion_Montaje_Eje.json`: cero interferencias entre eje original y gripper. `Auditoria_Final_Compacto.json`: referencias resueltas, restricciones sanas y carga de 3 kg sin masa forzada. `Lista_Piezas_y_Masas.json`: masas por ocurrencia.

La masa del cilindro está asignada con su valor de catálogo (0,740 kg, repartido en cuerpo y móvil); el resorte utiliza masa analítica. La manguera usa densidad representativa de PU de 1200 kg/m³. Roscas y componentes comerciales se simplifican geométricamente. El conjunto es un diseño académico preliminar: faltan tolerancias y planos de fabricación, FEM y ejecución del Generador de resortes. Fatiga presupone Si-Cr y granallado. Confirmar con cátedra az=10 m/s², β=12° y la interpretación de los conos.

La memoria vigente es `../../Memoria de Calculo/Memoria_Calculo_Gripper_GrupoA_Compacto.pdf`. La planilla `../../Calculos/Calculo_Gripper_GrupoA.xlsx` ya contiene esta revisión. La versión anterior y su memoria se conservan como historial.
