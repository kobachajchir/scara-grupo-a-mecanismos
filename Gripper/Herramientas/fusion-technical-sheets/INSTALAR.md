# Instalar fusion-technical-sheets en otro Codex

Este paquete contiene la skill adaptada para Inventor y Fusion, con papel configurable, compositor PDF y adaptador nativo IDW. Copiar la carpeta completa, incluidos los módulos de scripts y las referencias. Se excluyen caches de Python.

## Instalacion manual

1. Extraer la carpeta fusion-technical-sheets del ZIP.
2. Copiar esa carpeta completa dentro de la carpeta de skills del usuario:
   - Windows: %USERPROFILE%\.agents\skills\
   - macOS/Linux: ~/.agents/skills/
   El resultado debe ser .agents/skills/fusion-technical-sheets/SKILL.md, sin una carpeta adicional intermedia.
   Para limitarla a un proyecto, copiarla dentro de <proyecto>/.agents/skills/.
3. Iniciar una nueva sesion de Codex en el proyecto de destino.
4. Invocarla con $fusion-technical-sheets y describir las laminas requeridas.

Referencia oficial de instalacion manual:
https://developers.openai.com/api/reference/cli

## Dependencias del compositor PDF

El script scripts/componer.py necesita Python 3, reportlab y Pillow. Cuando se vaya a utilizar, instalar en el entorno Python que ejecutara el compositor:

    python -m pip install -r requirements.txt

requirements.txt esta incluido en esta carpeta. Las versiones no estaban fijadas en la skill original.

## Alcance del paquete

La conexion y las herramientas de acceso a Fusion/CAD deben estar disponibles y configuradas en el otro Codex. Este ZIP no instala Fusion, conectores ni credenciales, y no incluye modelos del proyecto. El compositor organiza informacion y vistas obtenidas del CAD real; no extrae por si solo la geometria de Fusion.

El nombre `fusion-technical-sheets` se conserva para no romper invocaciones existentes. La skill también admite Inventor: ver `references/inventor.md`. Para el adaptador nativo se necesita Inventor instalado y su servidor MCP; reportlab/Pillow se usan solo en la composición PDF alternativa. El autor, proyecto y formato se definen en la configuración, sin heredar datos de otro proyecto.
