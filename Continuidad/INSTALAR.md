# Instalar y retomar en otra PC con Windows

Cloná el repositorio con Git LFS siguiendo el [README](../README.md). Ejecutá los pasos en PowerShell, desde la raíz del clon y con la misma cuenta que va a abrir Inventor y Blender.

## 1. Programas base

- Instalá [Git para Windows](https://gitforwindows.org/) con Git LFS, [Claude Code](https://code.claude.com/docs/en/setup) y [Python 3.13 para Windows](https://www.python.org/downloads/windows/), con el comando `py` disponible. Iniciá sesión en Claude con tu cuenta. Para enviar cambios al repositorio, autenticáte en GitHub con una cuenta que tenga permisos de escritura.
- Para abrir y editar IAM, IPT, IDW y los estudios FEM nativos, necesitás Autodesk Inventor 2027. El servidor del proyecto respondió con Inventor **2027.2** en el equipo original. Iniciá Inventor una vez, completá la activación de Autodesk y dejalo abierto cuando uses MCP. [Registro del entorno original](../INVENTOR_MCP.md).
- Para la presentación podés abrir `Presentacion_Blender/Montajes_Presentacion.blend` con Blender 4.5 o posterior. Para usar MCP instalá [uv](https://docs.astral.sh/uv/getting-started/installation/) y abrí otra terminal para que `uv.exe` esté en PATH. El conector de Blender Lab requiere Blender 5.1 o posterior. [MCP de Blender Lab](https://www.blender.org/lab/mcp-server/).
- Excel o LibreOffice permiten recalcular las planillas. FreeCAD es opcional para la variante conceptual del gripper y sus scripts específicos. El ejecutable de Tectonic utilizado por el informe está en `Informe_Unificado/herramientas/`; en una PC nueva su primera compilación puede requerir acceso a Internet. FFmpeg se usa para regenerar videos, con el ejecutable del proyecto previo o el que provee `imageio-ffmpeg`.

## 2. Instalar el entorno del proyecto

Para instalar Inventor MCP y las bibliotecas de cálculo, planos, PDF y presentación:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File '.\Continuidad\Instalar-Entorno.ps1'
```

En una PC con Blender y uv, sumá `-BlenderComunitario` al final para reproducir el entorno de la presentación. Si vas a usar el conector de Blender Lab, sumá `-BlenderOficial`. Se pueden instalar ambos, pero iniciá un solo servidor dentro de Blender por vez en el puerto 9876. `-SinDependenciasDeCalculo` omite el entorno de cálculo si solo vas a preparar MCP.

El instalador deja los paquetes Python del proyecto en `.venv` y el servidor de Inventor en `%LOCALAPPDATA%\MCP\inventor-mcp`. Los conectores de Blender seleccionados van en carpetas vecinas. Si ya existe una instalación de un servidor, se conservan sus fuentes y se reutiliza su entorno. Las dependencias de Inventor MCP se fijan en `mcp[cli]==1.30.0` y `pywin32==312` para la revisión incluida.

Las skills están versionadas en [`.claude/skills/`](../.claude/skills/) y Claude Code las carga desde la raíz. Los paquetes de conectores incluyen su procedencia y licencias. [Fuentes de skills y conectores](conectores/README.md). [Documentación de skills de Claude Code](https://code.claude.com/docs/en/skills).

## 3. Abrir las apps y conectar desde Claude Code

Abrí una sesión de `claude` en la raíz del clon. En el primer inicio, aprobá los MCP del proyecto que vayas a usar. Revisá `/mcp` en Claude o `claude mcp list` en esa misma carpeta. La configuración de proyecto viene en [`.mcp.json`](../.mcp.json). [Configuración MCP en Claude Code](https://code.claude.com/docs/en/mcp).

| Servidor | Paso dentro de la aplicación | Consulta inicial |
| --- | --- | --- |
| `scara-inventor` | Abrí Inventor 2027 con la misma cuenta de Windows. | Llamá `connect`; después consultá la versión y el documento activo sin guardar. |
| `scara-blender` | En Preferencias → Add-ons → Install from Disk, elegí `%LOCALAPPDATA%\MCP\scara-blender-comunitario\addon.py` y habilitá MCP for Blender. En el visor 3D, abrí el panel lateral con N e iniciá el servidor local en el puerto 9876. | Consultá `get_scene_info`. |
| `scara-blender-lab` | En Blender 5.1 o posterior, instalá [`blender-lab-addon.zip`](conectores/blender-lab-addon.zip) desde disco, habilitá la extensión MCP y arrancá el servidor en 127.0.0.1:9876. | Consultá el resumen de objetos o de datos del archivo activo. |
| `scara-fusion` | En Autodesk Fusion, abrí Preferencias → General → API y activá el servidor MCP local. La URL predeterminada es `http://127.0.0.1:27182/mcp`. [Instrucciones de Autodesk](https://help.autodesk.com/cloudhelp/ENU/ADSKMCP-FusionDesktopMcp/files/ADSKMCP_FusionDesktopMcp_connecting_to_the_fusion_mcp_server_html.html). | Con Fusion abierto, consultá el documento activo si hay uno. |

Para comprobar Inventor sin depender de cómo Claude esté enumerando los servidores, usá el cliente de solo lectura guardado en el proyecto:

```powershell
$inventorPython = Join-Path $env:LOCALAPPDATA 'MCP\inventor-mcp\.venv\Scripts\python.exe'
& $inventorPython -X utf8 '.\Parte 7 - Gripper\Calculos\generador\inspeccionar_inventor_mcp.py'
```

Reportá por separado lo instalado, lo registrado, la respuesta de cada aplicación y lo que requiera una intervención manual. Un estado conectado en Claude indica que el proceso MCP arrancó. Confirmá además que la consulta llega a la aplicación.

## 4. Continuar el trabajo con las fuentes correctas

- Leé [el índice de entregables](../README.md#entregables-y-fuentes) y [las instrucciones de Claude](../CLAUDE.md). Usá el informe para identificar el modelo vigente y el índice de planos para encontrar cada hoja. Si Inventor solicita resolver un componente, buscá la revisión correspondiente dentro del clon o en el Centro de contenido de Inventor. Registrá las referencias que sigan faltando antes de cambiar un ensamblaje.
- Si clonaste en otro directorio, los PDF, planillas y recursos permanecen disponibles. Algunos scripts de regeneración de CAD, planos y presentación citan rutas antiguas. Antes de ejecutarlos, revisá sus entradas y salidas, ajustá esas rutas a la raíz de este clon y localizá la plantilla métrica `ISO.idw` de la instalación de Inventor. `Informe_Unificado/inventor/crear_planos_r03.py` y `Presentacion_Blender/crear_escenas.py` son ejemplos concretos.
- Para una tarea autorizada de regeneración del informe, seguí [los pasos del informe unificado](../Informe_Unificado/LEEME.md) con `.venv\Scripts\python.exe`. Para scripts que importan `bpy` o `FreeCAD`, usá el intérprete de la aplicación correspondiente.
- Si aparecen archivos con una primera línea que empieza con `version https://git-lfs.github.com/spec/v1`, abrí una terminal en el clon y ejecutá `git lfs install` y `git lfs pull`. Para recibir cambios posteriores usá `git pull --ff-only` y `git lfs pull`.
