from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'gripper/Gripper_1M';m=O/'Modelo_3D';f=O/'Verificaciones/FEM_Arandela_Refuerzo';f.mkdir(exist_ok=True)
translator=app.ApplicationAddIns.ItemById('{90AF7F40-0C01-11D5-8E83-0010B541CD80}')
ctx=app.TransientObjects.CreateTranslationContext();ctx.Type=13059;rows=[]
for name in ('Arandela_1L51090_Refuerzo',):
 file=m/(name+'.ipt');part=app.Documents.Open(str(file),False);mp=part.ComponentDefinition.MassProperties;mp.Accuracy=24580;mp.CacheResultsOnCompute=False
 opt=app.TransientObjects.CreateNameValueMap();translator.HasSaveCopyAsOptions(part,ctx,opt);medium=app.TransientObjects.CreateDataMedium();medium.FileName=str(f/(name+'.step'));translator.SaveCopyAs(part,ctx,opt,medium)
 rows.append({'pieza':name,'fuente':str(file),'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'step':medium.FileName,'volumen_mm3':mp.Volume*1000})
(f/'Procedencia_STEP.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
print('EXPORTADOS',json.dumps(rows))

