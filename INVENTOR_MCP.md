# Autodesk Inventor por MCP en Windows

Codex inicia `inventor-mcp` como proceso Python y se comunica por stdio. El servidor usa la API COM de Windows mediante pywin32. La conexión funciona sin puerto HTTP, clave de Autodesk o complemento en Inventor.

## Instalación en esta PC

- Servidor en `C:\Users\kobac\AppData\Local\MCP\inventor-mcp`.
- Python 3.13.17 en `C:\Users\kobac\AppData\Local\MCP\inventor-mcp\.venv\Scripts\python.exe`.
- Revisión del servidor `3809700ed2e34164f3c45bec5a50aed347448383`. El repositorio de origen está archivado. [NeonGlay/inventor-mcp](https://github.com/NeonGlay/inventor-mcp)
- Dependencias probadas `mcp[cli]==1.30.0` y `pywin32==312`. El servidor importa `mcp.server.fastmcp.FastMCP`, que dejó de estar disponible con esa ruta en MCP 2.x.

Para reproducir la instalación en Windows, comprobá que Inventor esté instalado y que `py -0p` muestre un Python compatible. El servidor requiere Python 3.12 o superior. Estos comandos usan Python 3.13 y suponen que todavía no existe la carpeta del servidor.

```powershell
$serverRoot = Join-Path $env:LOCALAPPDATA 'MCP\inventor-mcp'
New-Item -ItemType Directory -Path (Split-Path $serverRoot) -Force | Out-Null
git clone https://github.com/NeonGlay/inventor-mcp.git $serverRoot
py -3.13 -m venv (Join-Path $serverRoot '.venv')
$serverPython = Join-Path $serverRoot '.venv\Scripts\python.exe'
& $serverPython -m pip install 'mcp[cli]==1.30.0' 'pywin32==312'
```

## Configuración de Codex

En `C:\Users\kobac\.codex\config.toml` se agregó este bloque al final, conservando las entradas previas. En otra PC, usá las rutas absolutas de `$serverPython` y `$serverRoot` obtenidas allí. [Referencia de configuración de Codex](https://learn.chatgpt.com/docs/config-file/config-reference)

```toml
[mcp_servers.inventor]
command = 'C:\Users\kobac\AppData\Local\MCP\inventor-mcp\.venv\Scripts\python.exe'
args = ["-m", "src.server"]
cwd = 'C:\Users\kobac\AppData\Local\MCP\inventor-mcp'

[mcp_servers.inventor.env]
PYTHONPATH = 'C:\Users\kobac\AppData\Local\MCP\inventor-mcp'
```

`codex mcp get inventor` muestra el registro y el transporte. Cerrá y volvé a abrir Codex Desktop para cargar el servidor en la aplicación. Si querés quitar solo esta entrada, ejecutá `codex mcp remove inventor`. El respaldo previo es `C:\Users\kobac\.codex\config.toml.pre-inventor-20261201-130428.bak`.

## Verificación del 1 de diciembre de 2026

| Paso | Resultado |
| --- | --- |
| Importar `mcp`, `FastMCP`, `win32com.client` y `pythoncom` | Correcto con el Python del entorno virtual. |
| Inicializar por stdio | `initialize` respondió con el servidor `Autodesk Inventor`. |
| Enumerar herramientas | `list_tools` devolvió 36, entre ellas `connect`, `status` y `execute_python`. |
| Conectarse a Inventor | `connect` devolvió `Connected to running Inventor 2027.2`. |
| Consultar la versión y el documento activo | `execute_python` devolvió `{"version":"2027.2","documento_activo":null}`. |

La verificación usó un cliente Python con el mismo intérprete, argumentos, directorio de trabajo y `PYTHONPATH` que la configuración de Codex. La consulta no creó, editó ni guardó documentos CAD. Para repetirla, ejecutá desde la raíz del proyecto. Si querés consultar el nombre y el tipo de un documento, dejalo activo en Inventor antes de correr el comando.

```powershell
$serverPython = Join-Path $env:LOCALAPPDATA 'MCP\inventor-mcp\.venv\Scripts\python.exe'
& $serverPython -X utf8 '.\Parte 7 - Gripper\Calculos\generador\inspeccionar_inventor_mcp.py'
```

## Scripts del proyecto

Las dos copias de `modelar_mcp.py` e `inspeccionar_inventor_mcp.py` buscan primero en `%LOCALAPPDATA%\MCP\inventor-mcp` y conservan las rutas antiguas como alternativas. Ejecutalos con el Python del entorno virtual. `modelar_mcp.py` ejecuta etapas de modelado y puede modificar documentos según el script que se le pase.

`connect` busca una instancia abierta con `GetActiveObject` y usa `Dispatch` como alternativa. Si Inventor todavía necesita activación o muestra un diálogo de inicio, abrilo con la misma cuenta de Windows que Codex y completá ese paso antes de repetir la consulta. Evitá usar `EnsureDispatch` para este servidor. Si aparece un error vinculado a `gen_py`, diagnosticá la caché antes de intervenirla. [Notas de la API del servidor](https://github.com/NeonGlay/inventor-mcp/blob/main/docs/inventor-api-notes.md)

Las herramientas de alto nivel usan milímetros. Para longitudes con la API COM directa desde `execute_python`, usá centímetros. La skill `fusion-technical-sheets` se instala por separado para la preparación de planos, y el servidor también se instala por separado al clonar el proyecto.
