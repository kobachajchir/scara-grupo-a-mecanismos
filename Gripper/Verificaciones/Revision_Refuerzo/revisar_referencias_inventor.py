from pathlib import Path
import json
folder=Path(__file__).resolve().parent
root=folder.parents[1]
app.SilentOperation=True
rows=[]
for filename in ['Gripper_1L38065_V2.iam','Gripper_Refuerzo_Experimental.iam']:
    doc=app.Documents.Open(str(folder/filename),False)
    refs=doc.AllReferencedDocuments
    for i in range(1,refs.Count+1):
        r=refs.Item(i);path=Path(r.FullFileName)
        try:path.relative_to(root);inside=True
        except ValueError:inside=False
        rows.append({'ensamble':filename,'ruta':str(path),'existe':path.exists(),'dentro_gripper':inside})
(folder/'Referencias_Inventor.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print('REFERENCIAS',len(rows),'FALTANTES',[r for r in rows if not r['existe']],'EXTERNAS',[r for r in rows if not r['dentro_gripper']])
