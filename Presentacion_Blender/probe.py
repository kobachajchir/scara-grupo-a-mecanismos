import win32com.client,json
from pathlib import Path
app=win32com.client.GetActiveObject('Inventor.Application'); root=Path.cwd()
for name in ['Robot.iam','Robot_GrupoA.iam','Base_Columna.ipt','Caja_Reductora.ipt','Carcasa.ipt','Eje_z.ipt']:
 try:
  d=app.Documents.Open(str(root/name),False);c=d.ComponentDefinition
  if name.endswith('iam'):
   print(name,[(o.Name,Path(o.Definition.Document.FullFileName).name) for o in c.Occurrences if not o.Suppressed])
  else:
   b=c.SurfaceBodies.Item(1);r=b.RangeBox;print(name,[(p.X,p.Y,p.Z) for p in [r.MinPoint,r.MaxPoint]])
 except Exception as e:print(name,str(e))
b=app.Documents.Open(str(root/'Brida_Inf.ipt'),False).ComponentDefinition.SurfaceBodies.Item(1)
a=b.CalculateFacets(0.01); print('FACETS',len(a),[(type(x).__name__,len(x) if isinstance(x,tuple) else x) for x in a]);print('INDEX',a[-1][:18])
