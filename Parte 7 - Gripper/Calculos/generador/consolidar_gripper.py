"""Copia integral y verificable del material del gripper, sin mover originales."""
from pathlib import Path
import os,shutil,csv,hashlib,json

ROOT=Path.cwd().resolve();OUT=ROOT/'gripper';SOURCE=ROOT/'Parte 7 - Gripper'
if not SOURCE.is_dir():raise RuntimeError('Ejecutar desde la raíz original del proyecto')
if OUT.exists():raise FileExistsError('La carpeta gripper ya existe; no se sobrescribe')
items=[];excluded=[]
def collect(folder,target):
    for directory,dirs,names in os.walk(folder,followlinks=False):
        current=Path(directory)
        for name in list(dirs):
            p=current/name
            if name in {'node_modules','__pycache__','.git'} or p.is_symlink() or os.path.isjunction(p):
                excluded.append(str(p));dirs.remove(name)
        for name in names:
            f=current/name
            if f.suffix.lower()in {'.pyc','.pyo'}:continue
            items.append((f,target/f.relative_to(folder)))

# La jerarquía original se conserva para las referencias relativas de Inventor.
collect(SOURCE,Path('Parte 7 - Gripper'))
for relative in [
    'Eje_z.ipt',
    'Parte 2 - Diseño/Calculos/Calculo_Dinamico_SCARA_GrupoA.xlsx',
    'Parte 2 - Diseño/Memoria de Calculo/Memoria_Calculo_SCARA_Parte2_GrupoA.docx',
    'Parte 2 - Diseño/Memoria de Calculo/Memoria_Calculo_SCARA_Parte2.pdf',
]:
    f=ROOT/relative
    if not f.is_file():raise FileNotFoundError(f)
    items.append((f,Path(relative)))
guide=Path(r'C:\Users\kobac\Downloads\Mobile Devices\Guia N°7- Proyecto Integrador Mec y Elem de Maq - Año 2026 .pdf')
if not guide.is_file():raise FileNotFoundError(guide)
items.append((guide,Path('Fuentes')/guide.name))
theory=list(ROOT.parents[1].glob('Teoria Clase 5*.pdf'))
if not theory:raise FileNotFoundError('Teoría Clase 5 de resortes')
for f in theory:items.append((f,Path('Fuentes')/f.name))
skill=ROOT/'.agents/skills/fusion-technical-sheets'
if skill.is_dir():collect(skill,Path('Herramientas/fusion-technical-sheets'))

print('COPIANDO',len(items),'archivos;',round(sum(p.stat().st_size for p,_ in items)/1024**2,1),'MiB',flush=True)
OUT.mkdir()
records=[]
def digest(f):
    h=hashlib.sha256()
    with f.open('rb')as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
for src,rel in items:
    dest=OUT/rel;dest.parent.mkdir(parents=True,exist_ok=True)
    before=src.stat();shutil.copy2(src,dest);after=src.stat()
    if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):raise RuntimeError('La fuente cambió durante la copia: '+str(src))
    a,b=digest(src),digest(dest)
    if a!=b:raise RuntimeError('Copia no coincide: '+str(dest))
    records.append({'archivo':rel.as_posix(),'bytes':after.st_size,'sha256':b,'origen':str(src)})

readme='''# Gripper del robot SCARA - Grupo A

Esta carpeta reúne los modelos, planos, documentación, datos, cálculos, figuras,
animaciones, fuentes y herramientas del gripper. Se copiaron los archivos sin
mover ni modificar sus originales. Las versiones anteriores también se conservan.

## Abrir primero: revisión vigente

- **Planos completos, 23 hojas A4 vertical:** [PDF](Parte%207%20-%20Gripper/Planos/Planos_Gripper_GrupoA_A4.pdf).
- **Modelo compacto cerrado:** `Parte 7 - Gripper/Modelo 3D/Gripper_GrupoA_Compacto.iam`.
- **Modelo compacto abierto:** `Parte 7 - Gripper/Modelo 3D/Gripper_GrupoA_Compacto_Abierto.iam`.
- **Planos nativos editables:** los dos archivos `Gripper_GrupoA_*_A4.idw` en `Parte 7 - Gripper/Planos/`.
- **Planilla del gripper:** `Parte 7 - Gripper/Calculos/Calculo_Gripper_GrupoA.xlsx`.
- **Memoria vigente:** `Parte 7 - Gripper/Memoria de Calculo/Memoria_Calculo_Gripper_GrupoA_Compacto.pdf`.
- **Animación:** `Parte 7 - Gripper/Modelo 3D/Compacto/Animacion/Animacion_Agarre_GrupoA.gif`.
- **Intercambio STEP:** `Parte 7 - Gripper/Modelo 3D/Gripper_GrupoA_Compacto.step`.

## Qué contiene

- `Parte 7 - Gripper/`: material completo de la Parte 7, con piezas IPT,
  ensamblajes IAM, IDW, STEP, PDF, XLSX, CSV, resultados JSON, scripts, figuras,
  capturas, animaciones, revisiones y paquetes ZIP anteriores.
- `Eje_z.ipt`: pieza original de soporte necesaria para los montajes con el eje Z.
- `Parte 2 - Diseño/`: Excel dinámico del Grupo A y memorias de referencia usadas
  para los datos del robot; no es una copia del robot completo.
- `Fuentes/`: Guía N°7 y teoría de resortes de Clase 5. El catálogo FESTO está en
  `Parte 7 - Gripper/Revision/Festo_AEVU_catalogo.pdf`.
- `Herramientas/fusion-technical-sheets/`: skill adaptada para Inventor y Fusion.
- `CONTENIDO.csv`: inventario de archivos, tamaños, origen y SHA-256 de cada copia.
- `VERIFICACION_COPIA.json`: resumen de la consolidación y exclusiones técnicas.

## Uso y alcance

Mantener esta estructura de carpetas al trasladar el material: se preservó la
jerarquía original para las referencias relativas de Inventor. Los scripts y
algunos registros conservan rutas absolutas del entorno original; para regenerar
archivos en otra ubicación puede ser necesario adaptar esas rutas.

El modelo vigente es el **Compacto**. Los archivos sin ese sufijo, `OldVersions/`
y los contenidos de `Revision/` incluyen históricos, pruebas y material de trabajo;
no sustituyen los entregables señalados arriba.

Carga Grupo A: 3 kg y Ø87,5 mm. Los planos son preliminares: faltan tolerancias y
detalles de fabricación. El resorte sigue siendo el calculado a medida, pendiente
de selección comercial. Leer los LEEME del modelo y de los planos para su alcance.

Se excluyeron dependencias instaladas (`node_modules`), caches de Python y enlaces
a carpetas externas. Se conservaron los generadores y sus archivos de entrada.
'''
(OUT/'LEEME.md').write_text(readme,encoding='utf-8')
with(OUT/'CONTENIDO.csv').open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.DictWriter(f,fieldnames=['archivo','bytes','sha256','origen'],delimiter=';');w.writeheader();w.writerows(records)
summary={'carpeta':str(OUT),'archivos_copiados':len(records),'bytes_copiados':sum(r['bytes']for r in records),'copias_sha256_verificadas':True,'originales_conservados':True,'carpetas_tecnicas_excluidas':excluded}
(OUT/'VERIFICACION_COPIA.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False),flush=True)
