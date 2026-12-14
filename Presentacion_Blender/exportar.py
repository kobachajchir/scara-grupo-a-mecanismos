from pathlib import Path
import win32com.client,json,traceback
root=Path.cwd();out=root/'Presentacion_Blender';app=win32com.client.GetActiveObject('Inventor.Application')
allmesh={}; log=[]
def matrix(o):return [[o.Transformation.Cell(i,j) for j in range(1,5)] for i in range(1,5)]
def docmesh(d):
 path=d.FullFileName
 if path in allmesh:return path
 data=[]
 for b in d.ComponentDefinition.SurfaceBodies:
  a=b.CalculateFacets(0.003)
  data.append({'v':list(a[2]),'f':list(a[4])})
 allmesh[path]=data;return path
def walk(d):
 result=[]
 for o in d.ComponentDefinition.Occurrences:
  try:
   if o.Suppressed:continue
   cd=o.Definition;dd=cd.Document
   if dd.DocumentType==12290:result.append({'name':o.Name,'mesh':docmesh(dd),'matrix':matrix(o)})
   elif dd.FullFileName!=d.FullFileName:result.append({'name':o.Name,'children':walk(dd),'matrix':matrix(o)})
  except Exception as e:log.append(o.Name+': '+str(e))
 return result
scenes={}
for n in ['Base_Fundacion.ipt','Tubo.ipt','Brida_Inf.ipt','Brida_Sup.ipt','Caja_Reductora.ipt','Eje3.ipt','Eje1.ipt','Carcasa.ipt']:
 try:
  d=app.Documents.Open(str(root/n),False);scenes[n]={'mesh':docmesh(d)};print(n,flush=True)
 except Exception as e:log.append(n+str(e))
for n in ['Caja_Planetaria.iam','Rodamiento_J1.iam']:
 try:scenes[n]={'children':walk(app.Documents.Open(str(root/n),False))};print(n,flush=True)
 except Exception as e:log.append(n+str(e))
p=root/'gripper/Gripper_1M/Modelo_3D/Gripper_1_millon_Refuerzo_Experimental.iam'
try:
 d=app.Documents.Open(str(p),False);scenes['gripper']={'children':walk(d)};print('gripper',flush=True)
except Exception as e:log.append('gripper'+str(e))
(out/'geometria.json').write_text(json.dumps({'meshes':allmesh,'scenes':scenes,'log':log}),encoding='utf8');print('DONE',len(allmesh),log,flush=True)
