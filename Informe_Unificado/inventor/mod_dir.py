from math import pi
G=74120.155
def d(k,L): return (32*(k*(L/1000)/(G*1e6))/pi)**.25*1000
d1=d(3346058.3*(100/90)**4,116.0); d2=d(320120.32*(60/50)**4,35.0); print("d1,d2",d1,d2)
doc=[app.Documents.Item(i) for i in range(1,app.Documents.Count+1) if "Modal_14M" in app.Documents.Item(i).FullFileName and app.Documents.Item(i).FullFileName.endswith(".iam")][0]
for occ in doc.ComponentDefinition.Occurrences:
    n=occ.Name
    if "Barra A1" in n or "Barra A2" in n:
        pd=occ.Definition.Document
        pd.ComponentDefinition.Sketches.Item(1).SketchCircles.Item(1).Radius=(d1 if "A1" in n else d2)/20
        pd.Update2(False); pd.Save2(False)
doc.Update2(False); doc.Save2(False); print("ok")
