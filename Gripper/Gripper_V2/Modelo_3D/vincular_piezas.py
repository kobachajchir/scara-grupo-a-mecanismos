from pathlib import Path
import json
folder=Path(__file__).resolve().parent
app.SilentOperation=True
d=app.Documents.Open(str(folder/'Gripper_1L38065_V2.iam'),True)
ac=d.ComponentDefinition
for i in range(1,ac.Occurrences.Count+1):
    o=ac.Occurrences.Item(i)
    p=folder/Path(o.Definition.Document.FullFileName).name
    if not p.is_file():raise FileNotFoundError(str(p))
    o.Replace(str(p),False)
d.Update2(True);d.Save2(False)
refs=d.AllReferencedDocuments;rows=[]
for i in range(1,refs.Count+1):
    p=Path(refs.Item(i).FullFileName)
    rows.append({'archivo':str(p),'existe':p.is_file(),'en_modelo':p.parent==folder})
(folder/'Referencias_vinculadas.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
print('REFERENCIAS',len(rows),'EXTERNAS',[r for r in rows if not r['en_modelo']],'FALTANTES',[r for r in rows if not r['existe']])
