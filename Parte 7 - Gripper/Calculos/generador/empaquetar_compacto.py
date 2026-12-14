from pathlib import Path
import hashlib,json,shutil,zipfile
from PIL import Image,ImageDraw,ImageFont
G=Path(__file__).resolve().parent;B=G.parents[1];ROOT=B.parent
C=B/'Modelo 3D/Compacto'
for f in (C/'Capturas').glob('*.png'):shutil.copy2(f,B/'Figuras'/f.name)
# Contacto visual del ciclo para QA: inicio, descenso, agarre, elevación y liberación.
nums=[0,7,20,28,40,50,58,71]
strip=Image.new('RGB',(4*246,2*325),(255,255,255));d=ImageDraw.Draw(strip)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',12)
timeline=json.loads((C/'Animacion/timeline.json').read_text(encoding='utf-8'))
for i,n in enumerate(nums):
    im=Image.open(C/'Animacion/Frames'/timeline[n]['archivo']).convert('RGB');im.thumbnail((246,300))
    x=i%4*246;y=i//4*325;strip.paste(im,(x,y));d.text((x+5,y+303),str(n)+' '+timeline[n]['fase'][:29],font=font,fill='black')
strip.save(B/'Revision/QA_Animacion_Compacto.png')
files=[]
for name in ['Gripper_GrupoA_Compacto.iam','Gripper_GrupoA_Compacto_Abierto.iam','Gripper_GrupoA_Compacto.step','Montaje_Compacto_Eje_Z.iam','Animacion_Agarre_GrupoA.iam','LEEME_Gripper.md','Lista_Piezas_y_Masas.json','verificacion_movimiento.json']:
    files.append(B/'Modelo 3D'/name)
for f in C.rglob('*'):
    if f.is_file() and not any(p in f.parts for p in ['OldVersions','Frames']) and f.name!='progreso.json':files.append(f)
for name in ['Calculo_Gripper_GrupoA.xlsx','Resultados_Compacto_GrupoA.json','Resultados_Finales_CAD_GrupoA.json']:files.append(B/'Calculos'/name)
files.extend([B/'Memoria de Calculo/Memoria_Calculo_Gripper_GrupoA_Compacto.pdf',B/'CONTEXTO_Handoff.md',B/'PLAN_Gripper.md',ROOT/'Eje_z.ipt'])
for f in G.iterdir():
    if f.is_file() and (f.suffix in ['.py','.mjs','.json']) and (f.name.startswith('compacto') or f.name in ['cad_common.py','modelar_mcp.py','calculo_final_cad.py','memoria_compacto.py','memoria_final.py','componer_animacion.py','actualizar_planilla_compacto.mjs','ubicaciones_planilla.json','parametros_compacto.json','parametros_cad.json','empaquetar_compacto.py']):files.append(f)
files=sorted(set(files))
manifest=[]
for f in files:
    assert f.exists(),f
    manifest.append({'archivo':f.relative_to(ROOT).as_posix(),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
mf=C/'Manifest_Entrega_Compacto.json';mf.write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8');files.append(mf)
target=B/'Entrega_Gripper_GrupoA_Compacto.zip'
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
    for f in files:z.write(f,f.relative_to(ROOT).as_posix())
with zipfile.ZipFile(target)as z:assert z.testzip()is None
print(json.dumps({'paquete':str(target),'archivos':len(files),'tamano_MB':round(target.stat().st_size/1e6,2)},ensure_ascii=False))
