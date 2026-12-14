from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[3]
O=ROOT/'gripper/Verificaciones/Revision_Refuerzo';dest=O/'FEM_Comercial';dest.mkdir(exist_ok=True)
p=O/'Arandela_1L38065_V2.ipt';part=app.Documents.Open(str(p),False)
mp=part.ComponentDefinition.MassProperties;mp.Accuracy=24580;mp.CacheResultsOnCompute=False
translator=app.ApplicationAddIns.ItemById('{90AF7F40-0C01-11D5-8E83-0010B541CD80}')
ctx=app.TransientObjects.CreateTranslationContext();ctx.Type=13059
opts=app.TransientObjects.CreateNameValueMap();translator.HasSaveCopyAsOptions(part,ctx,opts)
medium=app.TransientObjects.CreateDataMedium();medium.FileName=str(dest/'Arandela_1L38065_V2.step')
translator.SaveCopyAs(part,ctx,opts,medium)
row={'pieza':'Arandela_1L38065_V2','fuente':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'step':medium.FileName,'volumen_mm3':mp.Volume*1000}
(dest/'Procedencia_STEP.json').write_text(json.dumps([row],indent=2),encoding='utf-8')
print('STEP ARANDELA V2',json.dumps(row))
