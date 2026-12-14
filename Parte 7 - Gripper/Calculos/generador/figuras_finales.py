from pathlib import Path
import json,shutil
G=Path(__file__).resolve().parent;B=G.parents[1];F=B/'Figuras';F.mkdir(exist_ok=True)
R=json.loads((B/'Calculos'/'Resultados_Finales_CAD_GrupoA.json').read_text(encoding='utf-8'))
def svg(name,body,w=760,h=320):
    text=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0L8,4L0,8" fill="#203f5c"/></marker></defs><rect width="100%" height="100%" fill="white"/><g font-family="Arial" font-size="16" fill="#203f5c" stroke="#203f5c">{body}</g></svg>'
    (F/name).write_text(text,encoding='utf-8')
svg('DCL_Carga_GrupoA.svg','''<rect x="285" y="65" width="190" height="190" fill="#edf1f5"/><path d="M285 125H475"/><g fill="none" marker-end="url(#a)" stroke-width="2"><path d="M210 100H282"/><path d="M550 100H478"/><path d="M295 120V43"/><path d="M465 120V43"/><path d="M380 180V296"/><path d="M380 180H180"/></g><g stroke="none"><text x="200" y="88">N = 965 N</text><text x="500" y="88">N = 965 N</text><text x="275" y="30">Tz</text><text x="455" y="30">Tz</text><text x="391" y="180">CG</text><text x="393" y="296">Fz = 59,43 N</text><text x="150" y="167">Fx</text><text x="500" y="195">Fy fuera del plano</text><text x="25" y="28">Grupo A: 3 kg · Ø87,5 mm · h = 63,717 mm</text></g>''')
svg('DCL_Vastago_Desbloqueo.svg','''<rect x="330" y="100" width="110" height="100" fill="#edf1f5"/><g marker-end="url(#a)" stroke-width="2" fill="none"><path d="M385 96V24"/><path d="M350 205V285"/><path d="M420 205V285"/></g><g stroke="none"><text x="405" y="40">p A η</text><text x="345" y="150">Vástago</text><text x="260" y="306">F2 = 902,14 N</text><text x="440" y="285">Fret ≤ 60 N</text><text x="30" y="65">Apertura hacia arriba</text><text x="30" y="100">pmin = 6,083 bar</text><text x="30" y="130">Regulación: 7 bar</text><text x="30" y="160">Tope: 12 mm</text></g>''')
points=[]
for de in [0,130-R['longitud_cerrado_mm'],130-R['longitud_abierto_mm'],130-R['longitud_bloque_mm']]:
    points.append((70+de*13,320-R['rigidez_N_mm']*de*.24))
path='M'+' L'.join(f'{x:.2f},{y:.2f}' for x,y in points)
body=f'<path d="M70 30V320H700" fill="none"/><path d="{path}" fill="none" stroke-width="2"/>'
for label,xy in zip(['Origen','Cerrado 616,56 N','Abierto 902,14 N','Bloque 1005,50 N'],points):
    if label=='Origen':continue
    x,y=xy;body+=f'<circle cx="{x}" cy="{y}" r="4"/><path d="M{x} {y}V320" stroke-dasharray="3 4"/><text x="{x-30}" y="{y-15}" stroke="none">{label}</text>'
body+='<g stroke="none"><text x="12" y="25">F [N]</text><text x="525" y="358">Flecha δ [mm]</text><text x="80" y="382">k = 23,799 N/mm · L0 = 130 mm · L1 = 104,093 mm · L2 = 92,093 mm</text></g>'
svg('Resorte_Fuerza_Flecha.svg',body,820,405)
for file in ['Gripper_Cerrado_Isometrica.png','Gripper_Cerrado_Corte_A_A.png','Gripper_Abierto_Corte_A_A.png']:
    shutil.copy2(B/'Modelo 3D'/'Capturas'/file,F/file)
print('FIGURAS',len(list(F.iterdir())))
