# Fuentes de conectores y skills

| Componente | Copia incluida y procedencia |
| --- | --- |
| Inventor MCP | [inventor-mcp.zip](inventor-mcp.zip), fuente MIT, revisión [3809700e](https://github.com/NeonGlay/inventor-mcp/tree/3809700ed2e34164f3c45bec5a50aed347448383). Las dependencias compatibles se fijan en [requirements-inventor-mcp.txt](../requirements-inventor-mcp.txt). |
| MCP comunitario de Blender | [blender-comunitario-mcp.zip](blender-comunitario-mcp.zip), fuente y lock de `mcp-for-blender` 2.2.6, revisión [7001b284](https://github.com/ahujasid/mcp-for-blender/tree/7001b2845a5673984de660b98f1ea9ba3b95f0a5). El `addon.py` de esa revisión coincide byte a byte con [el complemento conservado en la presentación](../../Presentacion_Blender/blender_mcp.py). |
| MCP de Blender Lab | [blender-lab-mcp.zip](blender-lab-mcp.zip) y [blender-lab-addon.zip](blender-lab-addon.zip), servidor y extensión, revisión [dbbf836a](https://projects.blender.org/lab/blender_mcp/src/commit/dbbf836ad4b1025f14a2b3b504c43903f39e0b04). Era la alternativa registrada en el entorno local. |
| Autodesk Fusion MCP | Configuración HTTP de proyecto para el servidor incluido en Fusion. [Instrucciones de Autodesk](https://help.autodesk.com/cloudhelp/ENU/ADSKMCP-FusionDesktopMcp/files/ADSKMCP_FusionDesktopMcp_connecting_to_the_fusion_mcp_server_html.html). |

La skill de planos de [.claude/skills/fusion-technical-sheets](../../.claude/skills/fusion-technical-sheets/) parte de la [adaptación del proyecto](../../.agents/skills/fusion-technical-sheets/) y conserva los scripts y referencias para Inventor y Fusion. Los generadores históricos siguen usando la copia bajo `.agents`. Si se actualiza una parte compartida de la skill, mantené ambas copias sincronizadas.

Las skills `inventor-modeling`, `inventor-din-parts`, `blender-core`, `blender-scene-setup`, `blender-lighting-lookdev`, `blender-rendering`, `blender-export-pipelines` y `blender-asset-qa` son copias del workflow del equipo a la revisión [05c06010](https://github.com/kobachajchir/workflow/tree/05c060107f2cb2d9318ce6c18b7bd41b17264fb0). Estas copias viajan dentro del clon y pueden usarse sin descargar el workflow general.
