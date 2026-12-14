exec(compile(open(__file__.replace('cad_08_validar.py','cad_common.py'),encoding='utf-8').read(),'cad_common.py','exec'))
assembly=app.Documents.ItemByName(str(OUT/'Gripper_GrupoA.iam'))
ac=assembly.ComponentDefinition
group=app.TransientObjects.CreateObjectCollection()
for i in range(1,ac.Occurrences.Count+1): group.Add(ac.Occurrences.Item(i))
results=ac.AnalyzeInterference(group)
data=[]
for i in range(1,results.Count+1):
    r=results.Item(i)
    data.append({'pieza1':r.OccurrenceOne.Name,'pieza2':r.OccurrenceTwo.Name,'volumen_mm3':r.Volume*1000})
(OUT/'interferencias_iniciales.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
print('INTERFERENCIAS',json.dumps(data))
# Inspect unconstrained origin circles without changing CAD.
d=app.Documents.ItemByName(str(OUT/'Arandela_Asiento_Precarga.ipt'))
s=d.ComponentDefinition.Sketches.Item(1)
print('BOCETO_ARANDELA',s.ConstraintStatus,'puntos',s.SketchPoints.Count)
for i in range(1,s.SketchPoints.Count+1):
    p=s.SketchPoints.Item(i)
    print('PUNTO',i,p.Geometry.X,p.Geometry.Y,'restricciones',p.Constraints.Count)
