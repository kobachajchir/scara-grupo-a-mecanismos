"""Inspecciona la API del add-in de análisis de tensión y el ensamble modal."""
import pythoncom
from pathlib import Path


def members(obj, label):
    try:
        ti = obj._oleobj_.GetTypeInfo()
        ta = ti.GetTypeAttr()
        names = []
        for i in range(ta.cFuncs):
            fd = ti.GetFuncDesc(i)
            names.append(ti.GetNames(fd.memid)[0])
        print(label, ti.GetDocumentation(-1)[0], sorted(set(names)))
    except Exception as e:
        print(label, "sin typeinfo", e)


sa = [a for a in app.ApplicationAddIns if a.ClassIdString.upper() == "{B3D04494-EDD2-4FDC-9EC2-30BAF8D6B77B}"][0]
members(sa.Automation, "SA.Automation")
doc = app.Documents.Open(str(Path(r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\inventor\Diseno_R03\Modal\MOD-00_Modal_SCARA_R03.iam")), True)
cd = doc.ComponentDefinition
for nm in ("SimulationManager", "AnalysisManager", "FEAManager"):
    try:
        o = getattr(cd, nm)
        members(o, nm)
    except Exception as e:
        print(nm, "no", e)
