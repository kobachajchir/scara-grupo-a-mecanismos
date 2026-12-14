# Informe unificado SCARA - Grupo A

- `Informe_SCARA_GrupoA.pdf`: informe para entregar.
- `Revision_de_datos_INTERNO.pdf`: diferencias de datos para decidir (no se entrega).
- `PENDIENTES_INVENTOR.md`: estado y trabajo de Inventor.
- `INFORME_PRIVADO_CAMBIOS_R01.md`: decisiones, cambios y continuación.
- `inventor/FEM/Mapas_de_color`: capturas de resultados en color.
- `tex/*.tex.in`: texto en LaTeX. **Es lo que se edita.** Los números van como `<<variable|decimales>>`.
- `tex/registro.py`: nomenclatura (N), datos (D), fórmulas (F), fuentes y origen. `tex/revision.py`: diferencias de datos.
- `calculo/motor.py`: todos los cálculos. Los valores alternativos se pasan como parámetro de `calcular()` (por ejemplo `acopl=False`, `fe=2`).
- `calculo/verificacion_revision.py`: contraste cinemático y de precarga R01. El script anterior conserva el contraste histórico.
- `figuras/`: esquemas. `modelos/`: eje Z (STEP simplificado y render).
- `tex/salida/`: LaTeX generado. No editar.

Recompilar, desde `tex/`:

    python ../calculo/motor.py -q
    python ../calculo/verificacion_revision.py
    python ../figuras/graficos.py
    python ../inventor/rotular_gripper.py
    python build.py ../herramientas/tectonic.exe
