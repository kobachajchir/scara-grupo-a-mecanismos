from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[3];G=ROOT/'gripper';P=G/'Parte 7 - Gripper/Modelo 3D/Compacto';O=G/'Verificaciones/Revision_Refuerzo';O.mkdir(exist_ok=True)
src=G/'Parte 7 - Gripper/Modelo 3D/Gripper_GrupoA_Compacto.iam';dst=O/'Gripper_Refuerzo_Experimental.iam'
old=app.SilentOperation;app.SilentOperation=True
try:
    spring=app.Documents.Open(str(P/'Resorte_Compacto_Cerrado.ipt'),False);spring.SaveAs(str(O/'Resorte_Revision.ipt'),True)
    source=app.Documents.Open(str(src),False);source.SaveAs(str(dst),True)
    d=app.Documents.Open(str(dst),True);d.Activate();ac=d.ComponentDefinition
    for i in range(1,ac.Occurrences.Count+1):
        o=ac.Occurrences.Item(i)
        if o.Name.startswith('Lengueta_acero_'):o.Replace(str(O/'Lengueta_Acero.ipt'),False)
        elif o.Name=='Cono_desbloqueo':o.Replace(str(O/'Cono_Desbloqueo_Compacto.ipt'),False)
        elif o.Name=='Resorte_compresion':o.Replace(str(O/'Resorte_Revision.ipt'),False)
    d.Update2(True);d.Save2(False)
    translator=app.ApplicationAddIns.ItemById('{90AF7F40-0C01-11D5-8E83-0010B541CD80}');ctx=app.TransientObjects.CreateTranslationContext();ctx.Type=13059
    rows=[]
    for name in ('Lengueta_Acero','Cono_Desbloqueo_Compacto'):
        file=O/(name+'.ipt');part=app.Documents.Open(str(file),False);mp=part.ComponentDefinition.MassProperties;mp.Accuracy=24580;mp.CacheResultsOnCompute=False
        opts=app.TransientObjects.CreateNameValueMap();translator.HasSaveCopyAsOptions(part,ctx,opts);medium=app.TransientObjects.CreateDataMedium();medium.FileName=str(O/(name+'.step'));translator.SaveCopyAs(part,ctx,opts,medium)
        rows.append({'pieza':name,'fuente':str(file),'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'step':medium.FileName,'volumen_mm3':mp.Volume*1000})
    (O/'Procedencia_STEP.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
    auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
    checks=[]
    for s in (0,3,6):
        ac.Parameters.Item('Carrera_Apertura').Expression=str(s)+' mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
        c=app.TransientObjects.CreateObjectCollection();other=app.TransientObjects.CreateObjectCollection()
        for i in range(1,ac.Occurrences.Count+1):
            occ=ac.Occurrences.Item(i)
            (c if occ.Name.startswith('Lengueta_acero_') or occ.Name=='Cono_desbloqueo' else other).Add(occ)
        found=ac.AnalyzeInterference(c,other);pairs=[]
        for i in range(1,found.Count+1):
            x=found.Item(i);pairs.append({'a':x.OccurrenceOne.Name,'b':x.OccurrenceTwo.Name,'volumen_cm3':x.Volume})
        checks.append({'carrera_mm':s,'pares':pairs})
    (O/'Interferencias_preliminares.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True);ac.Occurrences.ItemByName('Resorte_compresion').Definition.Document.Save2(False);d.Save2(False)
    print('REFUERZO_MONTADO',json.dumps(checks))
finally:app.SilentOperation=old
