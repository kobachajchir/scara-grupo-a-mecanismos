from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'gripper/Gripper_1M';M=O/'Modelo_3D';d=app.Documents.Open(str(M/'Gripper_1_millon_Refuerzo_Experimental.iam'),True)
refs=[]
for i in range(1,d.AllReferencedDocuments.Count+1):
 p=Path(d.AllReferencedDocuments.Item(i).FullFileName);refs.append({'archivo':str(p),'existe':p.exists(),'en_carpeta_modelo':p.parent==M})
(O/'Verificaciones/Referencias_modelo_refuerzo.json').write_text(json.dumps(refs,indent=2,ensure_ascii=False),encoding='utf-8')
translator=app.ApplicationAddIns.ItemById('{90AF7F40-0C01-11D5-8E83-0010B541CD80}');ctx=app.TransientObjects.CreateTranslationContext();ctx.Type=13059
opt=app.TransientObjects.CreateNameValueMap();translator.HasSaveCopyAsOptions(d,ctx,opt);medium=app.TransientObjects.CreateDataMedium();medium.FileName=str(M/'Gripper_1M_Refuerzo_Envolvente.step')
translator.SaveCopyAs(d,ctx,opt,medium)
print('REFERENCIAS',len(refs),'EXTERNAS',[r for r in refs if not r['en_carpeta_modelo']],'FALTANTES',[r for r in refs if not r['existe']],'STEP',medium.FileName)

