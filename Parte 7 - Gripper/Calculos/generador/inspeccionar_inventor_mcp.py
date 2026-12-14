"""Cliente MCP de diagnostico; no modifica ni guarda documentos CAD."""
import asyncio
import os
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    locations = [
        Path(os.environ['LOCALAPPDATA']) / 'MCP' / 'inventor-mcp',
        Path(r'D:\MCPs y Skills\inventor-mcp'),
        Path(r'D:\MCP Inventor\inventor-mcp'),
    ]
    server = next((path for path in locations if (path / 'src' / 'server.py').is_file()), None)
    if server is None:
        raise FileNotFoundError('No se encontró el servidor MCP de Inventor en las rutas configuradas')
    params = StdioServerParameters(
        command=sys.executable,
        args=['-m', 'src.server'],
        cwd=str(server),
        env={'PYTHONPATH': str(server)},
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            info = await session.initialize()
            print('MCP:', info.serverInfo.model_dump_json(), flush=True)
            available = await session.list_tools()
            print('TOOLS:', ', '.join(t.name for t in available.tools), flush=True)
            result = await session.call_tool('connect', {})
            print(result.model_dump_json(), flush=True)
            if result.isError:
                raise RuntimeError('Inventor no respondió a connect')
            code = open(sys.argv[1], encoding='utf-8').read() if len(sys.argv) > 1 else '''
import json
active = app.ActiveDocument
print(json.dumps({
    'version': app.SoftwareVersion.DisplayVersion,
    'documento_activo': {
        'nombre': active.DisplayName,
        'tipo': active.DocumentType,
    } if active is not None else None,
}, ensure_ascii=False))
'''
            result = await session.call_tool('execute_python', {'code': code})
            print(result.model_dump_json(), flush=True)
            if result.isError or any(
                item.type == 'text' and item.text.startswith('Traceback (most recent call last):')
                for item in result.content
            ):
                raise RuntimeError('Falló la consulta de Inventor')

if __name__ == '__main__':
    asyncio.run(asyncio.wait_for(main(), timeout=75))
