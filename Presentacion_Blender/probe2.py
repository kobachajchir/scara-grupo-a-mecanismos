import win32com.client,json
from pathlib import Path
app=win32com.client.GetActiveObject('Inventor.Application');root=Path.cwd()
out={}
for name in ['Robot_GrupoA.iam','Ensamblaje_Robot.iam','Caja_Planetaria.iam']:
 d=next((x for x in app.Documents if x.FullFileName.lower()==str(root/name).lower()),None)
 if d:
  rows=[]
  for o in d.ComponentDefinition.Occurrences:
   try:rows.append({'name':o.Name,'path':o.Definition.Document.FullFileName,'matrix':[[o.Transformation.Cell(i,j) for j in range(1,5)] for i in range(1,5)]})
   except:rows.append({'name':o.Name,'bad':True})
  out[name]=rows
print(json.dumps(out,indent=2));(root/'Presentacion_Blender/ocurrencias.json').write_text(json.dumps(out,indent=2))
