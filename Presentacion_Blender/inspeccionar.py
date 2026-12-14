from pathlib import Path
import win32com.client,json
app=win32com.client.GetActiveObject('Inventor.Application')
root=Path.cwd(); out=root/'Presentacion_Blender'
res={}
for name in ['Ensamblaje_Robot.iam','Robot_GrupoA.iam','Tubo_Bridas_Soldado.iam','Base_Empotramiento.ipt','Columna.ipt','Tubo.ipt','Brida_Inf.ipt','Brida_Sup.ipt','Caja_Planetaria.iam','Eje1.ipt']:
 try:
  d=app.Documents.Open(str(root/name),False); c=d.ComponentDefinition
  r={'path':d.FullFileName}
  if name.endswith('iam'):
   r['occ']=[{'name':o.Name,'path':o.Definition.Document.FullFileName,'matrix':[[o.Transformation.Cell(i,j) for j in range(1,5)] for i in range(1,5)]} for o in c.Occurrences]
  else:
   b=c.SurfaceBodies.Item(1);rb=b.RangeBox;r['bbox']=[[p.X,p.Y,p.Z] for p in (rb.MinPoint,rb.MaxPoint)]
   if name=='Brida_Inf.ipt':
    try:r['facets']=str(b.CalculateFacets(0.01))[:1800]
    except Exception as e:r['facet_error']=str(e)
  res[name]=r
 except Exception as e:res[name]={'error':str(e)}
(out/'inspeccion.json').write_text(json.dumps(res,indent=2),encoding='utf8')
print(json.dumps(res,indent=2))
