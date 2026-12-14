from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[3];G=ROOT/'gripper';O=G/'Verificaciones/FEM';P=G/'Parte 7 - Gripper/Modelo 3D/Compacto'
old=app.SilentOperation;app.SilentOperation=True
try:
    translator=app.ApplicationAddIns.ItemById('{90AF7F40-0C01-11D5-8E83-0010B541CD80}')
    ctx=app.TransientObjects.CreateTranslationContext();ctx.Type=13059
    rows=[]
    for name in ('Mordaza_Aluminio_6061','Lengueta_Acero','Soporte_Compacto_6061','Arandela_Precarga_Compacta','Cono_Bloqueo_Compacto','Cono_Desbloqueo_Compacto'):
        source=P/(name+'.ipt');copy=O/(name+'_FEM.ipt')
        if not copy.exists():app.Documents.Open(str(source),False).SaveAs(str(copy),True)
        d=app.Documents.Open(str(copy),False);cd=d.ComponentDefinition
        previous=cd.MassProperties.Volume*1000
        mp=cd.MassProperties;mp.Accuracy=24580;mp.CacheResultsOnCompute=False
        opt=app.TransientObjects.CreateNameValueMap();translator.HasSaveCopyAsOptions(d,ctx,opt)
        dst=O/(name+'.step');medium=app.TransientObjects.CreateDataMedium();medium.FileName=str(dst);translator.SaveCopyAs(d,ctx,opt,medium)
        bb=cd.RangeBox
        rows.append({'pieza':name,'fuente':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'step':str(dst),'volumen_mm3':cd.MassProperties.Volume*1000,'volumen_mm3_precision_previa':previous,'precision':'kVeryHigh','material':d.ActiveMaterial.DisplayName,'bbox_mm':[[bb.MinPoint.X*10,bb.MinPoint.Y*10,bb.MinPoint.Z*10],[bb.MaxPoint.X*10,bb.MaxPoint.Y*10,bb.MaxPoint.Z*10]]})
    (O/'Procedencia_STEP.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf-8')
    print('EXPORTADOS',len(rows),'sólidos STEP nativos para FEM')
finally:app.SilentOperation=old
