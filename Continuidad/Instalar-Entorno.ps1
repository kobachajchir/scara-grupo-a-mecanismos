[CmdletBinding()]
param(
    [switch]$BlenderComunitario,
    [switch]$BlenderOficial,
    [switch]$SinDependenciasDeCalculo
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$mcpRoot = Join-Path $env:LOCALAPPDATA 'MCP'
$packages = Join-Path $PSScriptRoot 'conectores'

function Invoke-Checked {
    param([string]$Executable, [string[]]$Arguments)
    & $Executable @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$Executable termino con codigo $LASTEXITCODE."
    }
}

function Install-ConnectorSources {
    param([string]$Folder, [string]$Archive, [string]$EntryFile)

    $destination = Join-Path $mcpRoot $Folder
    $entry = Join-Path $destination $EntryFile
    if (Test-Path -LiteralPath $entry -PathType Leaf) {
        Write-Host "Se conservan los archivos de $destination"
        return
    }
    if (Test-Path -LiteralPath $destination) {
        throw "La carpeta $destination ya existe y le falta $EntryFile. Revisala antes de continuar."
    }
    $archivePath = Join-Path $packages $Archive
    $header = [byte[]]::new(2)
    $inputFile = [IO.File]::OpenRead($archivePath)
    try { $read = $inputFile.Read($header, 0, $header.Length) }
    finally { $inputFile.Dispose() }
    if ($read -ne 2 -or $header[0] -ne 80 -or $header[1] -ne 75) {
        throw "$Archive no es un ZIP descargado. Desde el clon, ejecuta git lfs pull."
    }
    $staging = Join-Path $mcpRoot (".scara-" + [guid]::NewGuid().ToString('N'))
    Expand-Archive -LiteralPath $archivePath -DestinationPath $staging
    $extracted = Join-Path $staging $Folder
    if (-not (Test-Path -LiteralPath (Join-Path $extracted $EntryFile) -PathType Leaf)) {
        throw "$Archive no contiene $Folder/$EntryFile. Los archivos quedaron en $staging."
    }
    Move-Item -LiteralPath $extracted -Destination $destination
    Remove-Item -LiteralPath $staging
}

function Install-PythonEnvironment {
    param([string]$Location, [string]$Requirements)

    $python = Join-Path $Location 'Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
        Invoke-Checked -Executable $launcher -Arguments @('-3.13', '-m', 'venv', $Location)
    }
    Invoke-Checked -Executable $python -Arguments @('-m', 'pip', 'install', '-r', $Requirements)
}

$launcher = (Get-Command py.exe -ErrorAction Stop).Source
Invoke-Checked -Executable $launcher -Arguments @('-3.13', '--version')
if ($BlenderComunitario -or $BlenderOficial) {
    $uv = (Get-Command uv.exe -ErrorAction Stop).Source
}

New-Item -ItemType Directory -Force -Path $mcpRoot | Out-Null
Install-ConnectorSources -Folder 'inventor-mcp' -Archive 'inventor-mcp.zip' -EntryFile 'src\server.py'
$inventorRoot = Join-Path $mcpRoot 'inventor-mcp'
Install-PythonEnvironment -Location (Join-Path $inventorRoot '.venv') `
    -Requirements (Join-Path $PSScriptRoot 'requirements-inventor-mcp.txt')

if (-not $SinDependenciasDeCalculo) {
    Install-PythonEnvironment -Location (Join-Path $root '.venv') `
        -Requirements (Join-Path $PSScriptRoot 'requirements-proyecto.txt')
}

if ($BlenderComunitario) {
    Install-ConnectorSources -Folder 'scara-blender-comunitario' -Archive 'blender-comunitario-mcp.zip' -EntryFile 'addon.py'
    $community = Join-Path $mcpRoot 'scara-blender-comunitario'
    Invoke-Checked -Executable $uv -Arguments @('--directory', $community, 'sync', '--locked', '--no-dev')
    Write-Host "Add-on comunitario para instalar en Blender: $(Join-Path $community 'addon.py')"
}

if ($BlenderOficial) {
    Install-ConnectorSources -Folder 'blender_mcp' -Archive 'blender-lab-mcp.zip' -EntryFile 'mcp\pyproject.toml'
    $blenderLab = Join-Path $mcpRoot 'blender_mcp\mcp'
    Invoke-Checked -Executable $uv -Arguments @('--directory', $blenderLab, 'sync', '--no-dev')
    Write-Host "Extension de Blender Lab para instalar en Blender: $(Join-Path $packages 'blender-lab-addon.zip')"
}

Write-Host 'Segui Continuidad/INSTALAR.md para abrir las aplicaciones y conectar Claude Code desde la raiz del clon.'
