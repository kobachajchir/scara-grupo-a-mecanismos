from math import pi
G=74120.155
def d(k,L): return (32*(k*(L/1000)/(G*1e6))/pi)**.25*1000
d1=d(1224491.08,116.0); d2=d(32588.17,35.0); print("d1,d2",d1,d2)
import os
p=r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Diseno_R03\Modal_14M\MOD-00_Modal_SCARA_R03.iam"
doc=app.Documents.Open(p,True)
for occ in doc.ComponentDefinition.Occurrences:
    n=occ.Name
    if "Barra A1" in n or "Barra A2" in n:
        pd=occ.Definition.Document
        r=(d1 if "A1" in n else d2)/20
        s=pd.ComponentDefinition.Sketches.Item(1)
        s.SketchCircles.Item(1).Radius=r
        pd.Update2(False); pd.Save2(False)
        print(n,pd.FullFileName,pd.ComponentDefinition.MassProperties.Mass)
doc.Update2(False); doc.Save2(False)
print(doc.FullFileName)
