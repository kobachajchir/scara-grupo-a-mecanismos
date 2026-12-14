"""Ejecuta etapas locales de modelado mediante el protocolo MCP stdio."""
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
    server=next((p for p in locations if (p/'src/server.py').exists()),None)
    if server is None:raise FileNotFoundError('No se encontró el servidor MCP de Inventor en las rutas configuradas')
    params=StdioServerParameters(command=sys.executable,args=['-X','utf8','-m','src.server'],cwd=str(server))
    async with stdio_client(params) as (r,w):
        async with ClientSession(r,w) as s:
            await s.initialize()
            print((await s.call_tool('connect',{})).content,flush=True)
            for filename in sys.argv[1:]:
                p=Path(filename).resolve()
                code="__file__="+repr(str(p))+"\ntry:\n exec(compile(open("+repr(str(p))+", encoding='utf-8').read(), "+repr(str(p))+", 'exec'))\nexcept Exception:\n import traceback\n print('ERROR:')\n traceback.print_exc(file=__import__('sys').stdout)"
                result=await s.call_tool('execute_python',{'code':code})
                messages='\n'.join(c.text for c in result.content if c.type=='text')
                print(messages,flush=True)
                log=p.parent/'registro_modelado_mcp.txt'
                with log.open('a',encoding='utf-8') as f:
                    f.write('\nETAPA '+p.name+'\n'+messages+'\n')
                if result.isError or 'ERROR:' in messages:
                    raise RuntimeError('Etapa interrumpida: '+p.name)

if __name__=='__main__':
    asyncio.run(main())
