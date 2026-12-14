# Proyecto Integrador SCARA · Grupo A

El repositorio reúne el informe, el CAD de Inventor, los planos editables y en PDF, las planillas y cálculos, los estudios FEM, el gripper, la presentación de Blender y sus respaldos. Los binarios se versionan con Git LFS.

## Abrir en otra PC con Windows

Instalá Git para Windows con Git LFS. Usá una cuenta de GitHub con acceso a este repositorio privado. Si usás GitHub CLI para autenticarte, ejecutá `gh auth login` y `gh auth setup-git`.

```powershell
git lfs install
New-Item -ItemType Directory -Force -Path 'D:\ProyectoMecanismos' | Out-Null
git clone -c core.longpaths=true https://github.com/kobachajchir/scara-grupo-a-mecanismos.git 'D:\ProyectoMecanismos\Trabajo Practico Integrador'
Set-Location -LiteralPath 'D:\ProyectoMecanismos\Trabajo Practico Integrador'
git lfs pull
```

La carpeta de destino debe estar vacía o no existir. Conservá esa ruta si tenés disco D:, porque algunos generadores históricos tienen rutas absolutas. El [instructivo de instalación](Continuidad/INSTALAR.md) cubre también el caso de otra ubicación.

## Continuar con Claude Code

Con Claude Code instalado y autenticado, iniciá `claude` en la raíz del clon. Pegá este mensaje:

> Leé CLAUDE.md y Continuidad/INSTALAR.md. Prepará el entorno de este repositorio en esta PC y confirmá qué herramientas y conectores quedaron disponibles. Conservá los archivos del proyecto. Al terminar la instalación, resumí el estado y esperá la siguiente tarea de diseño.

Claude Code carga las [skills de proyecto](.claude/skills/) desde el clon y lee los servidores de [`.mcp.json`](.mcp.json). Para activar CAD o Blender mediante MCP, abrí la aplicación correspondiente en la misma sesión de Windows.

## Entregables y fuentes

| Material | Ubicación |
| --- | --- |
| Informe para entregar y fuentes | [Informe PDF](Informe_Unificado/Informe_SCARA_GrupoA.pdf) · [Guía del informe](Informe_Unificado/LEEME.md) · [Plantillas LaTeX](Informe_Unificado/tex/) |
| Carpeta de planos | [PDF completo](Informe_Unificado/planos/Carpeta_de_planos_SCARA_GrupoA.pdf) · [Índice de 39 planos](Informe_Unificado/planos/00_Indice_de_planos.txt) · [Láminas individuales](Informe_Unificado/planos/) |
| CAD editable y planos Inventor | [Inventor](Informe_Unificado/inventor/) · [Diseño R03](Informe_Unificado/inventor/Diseno_R03/) · [Planos R03](Informe_Unificado/inventor/Planos_R03/) |
| Cálculos y ensayos | [Motor de cálculo y resultados](Informe_Unificado/calculo/) · [FEM nativo](Informe_Unificado/inventor/FEM_Inventor/) |
| Gripper | [Inventario de versiones](Gripper/LEEME.md) · [Guía 7 y fuentes](Parte%207%20-%20Gripper/) |
| Presentación | [PowerPoint del Grupo A](Presentacion_Final/Presentacion_SCARA_GrupoA.pptx) · [Escena y renders de Blender](Presentacion_Blender/LEEME.md) |
| Decisiones y pendientes | [Estado de referencia](Informe_Unificado/ESTADO_ACTUAL_PROYECTO.md) · [Traspaso técnico](Informe_Unificado/TRASPASO_PROYECTO.md) · [Inventor y FEM](Informe_Unificado/PENDIENTES_INVENTOR.md) |

Los respaldos conservan el estado histórico. Para continuar, identificá la revisión en el informe y confirmala contra los planos y fuentes de la tarea.
