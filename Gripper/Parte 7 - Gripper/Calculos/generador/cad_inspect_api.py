import json
print('DOCUMENTOS',[(app.Documents.Item(i).DisplayName,app.Documents.Item(i).Dirty) for i in range(1,app.Documents.Count+1)])
part=None
for i in range(1,app.Documents.Count+1):
    d=app.Documents.Item(i)
    if d.DocumentType==12290 and not d.FullFileName:
        part=d
        break
if part:
    for label,obj in [('CoilFeatures',part.ComponentDefinition.Features.CoilFeatures),('Sketch',part.ComponentDefinition.Sketches.Item(1) if part.ComponentDefinition.Sketches.Count else part.ComponentDefinition.Sketches)]:
        ti=obj._oleobj_.GetTypeInfo()
        attr=ti.GetTypeAttr()
        print(label,attr)
        for i in range(100):
            try: desc=ti.GetFuncDesc(i)
            except Exception: break
            names=ti.GetNames(desc[0])
            if any(k in names[0] for k in ['Add','Create','Constraint','Origin']):
                print(names,desc)
