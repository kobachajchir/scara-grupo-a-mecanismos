from pathlib import Path
import json,hashlib,zipfile,csv
from pypdf import PdfReader,PdfWriter
ROOT=Path(__file__).resolve().parents[3];B=ROOT/'Parte 7 - Gripper';O=B/'Planos';I=json.loads((O/'Inventario_y_Derivados.json').read_text(encoding='utf-8'))
writer=PdfWriter();summary=[]
for stem,expected in [('Gripper_GrupoA_Conjunto_A4',7),('Gripper_GrupoA_Piezas_A4',16)]:
    r=PdfReader(O/(stem+'.pdf'));assert len(r.pages)==expected
    audit=json.loads((O/(stem+'.audit.json')).read_text(encoding='utf-8'))
    assert len(audit['sheets'])==expected
    for page,s in zip(r.pages,audit['sheets']):
        w,h=float(page.mediabox.width)*25.4/72,float(page.mediabox.height)*25.4/72
        # El traductor nativo redondea MediaBox a puntos enteros (595 × 842).
        # Normalizar solo el papel, sin escalar ni alterar el dibujo vectorial.
        assert abs(w-210)<.15 and abs(h-297)<.15,(stem,w,h)
        page.mediabox.upper_right=(210*72/25.4,297*72/25.4)
        page.cropbox.upper_right=page.mediabox.upper_right
        assert all(d['attached']for d in s['dimensions'])
        txt=page.extract_text()or'';assert s['code']in txt and 'PRELIMINAR'in txt
        assert 'AutoFinalRobo2'not in txt
        writer.add_page(page);writer.add_outline_item(s['code'],len(writer.pages)-1)
        summary.append({'hoja':s['code'],'dimensiones_asociativas':len(s['dimensions']),'vistas':len(s['views']),'papel_mm':[210,297],'papel_nativo_redondeado_mm':[w,h]})
writer.add_metadata({'/Title':'Planos Gripper Grupo A - A4 vertical','/Subject':'Conjunto, corte, despiece y piezas; revisión preliminar C'})
target=O/'Planos_Gripper_GrupoA_A4.pdf'
with target.open('wb')as f:writer.write(f)
for p,h in I['fuentes_sha256'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,'Maestro modificado'
with(O/'Lista_Piezas.csv').open('w',encoding='utf-8-sig',newline='')as f:
    cw=csv.writer(f,delimiter=';');cw.writerow(['Posicion','Archivo','Cantidad','Material CAD','Masa unitaria CAD kg'])
    for r in I['bom']:cw.writerow([r['id'],Path(r['archivo']).name,r['cantidad'],r['material'],r['masa_unitaria_kg']])
(O/'Verificacion_Entrega.json').write_text(json.dumps({'paginas':len(summary),'cotas_asociativas':sum(s['dimensiones_asociativas']for s in summary),'maestros_sin_cambios':True,'hojas':summary},indent=2,ensure_ascii=False),encoding='utf-8')
files=set()
for f in O.rglob('*'):
    if f.is_file()and'OldVersions'not in f.parts and not f.name.startswith('Prueba_')and not f.name.endswith('.progress.json'):files.add(f)
for item in I['bom']:files.add(Path(item['archivo']))
for name in ['Carga_GrupoA.ipt','Resorte_Compacto_Abierto.ipt']:files.add(B/'Modelo 3D/Compacto'/name)
for p in I['fuentes_sha256']:files.add(Path(p))
for f in(ROOT/'.agents/skills/fusion-technical-sheets').rglob('*'):
    if f.is_file()and'__pycache__'not in f.parts:files.add(f)
for name in ['configurar_planos.py','planos_derivados.py','planos_construir.py','planos_revisar.py','planos_terminar.py','modelar_mcp.py','cerrar_entrega_planos.py']:files.add(Path(__file__).parent/name)
archive=B/'Entrega_Planos_Gripper_GrupoA_A4.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as z:
    for f in sorted(files):z.write(f,f.relative_to(ROOT))
with zipfile.ZipFile(archive)as z:assert z.testzip()is None
print(json.dumps({'paginas':len(summary),'cotas':sum(s['dimensiones_asociativas']for s in summary),'archivos':len(files),'paquete_MB':round(archive.stat().st_size/1e6,2)},ensure_ascii=False))
