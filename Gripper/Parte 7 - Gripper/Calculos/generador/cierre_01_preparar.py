from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[3];G=ROOT/'gripper';O=G/'Verificaciones';P=G/'Parte 7 - Gripper/Modelo 3D/Compacto'
old=app.SilentOperation;app.SilentOperation=True
try:
    for folder in ('Resorte','FEM','Uniones','Fuentes','Consulta_Catedra'):(O/folder).mkdir(exist_ok=True)
    for name in ('Mordaza_Aluminio_6061','Lengueta_Acero','Soporte_Compacto_6061'):
        dst=O/'FEM'/(name+'_FEM.ipt')
        if not dst.exists():app.Documents.Open(str(P/(name+'.ipt')),False).SaveAs(str(dst),True)
    dst=O/'Resorte/Comprobacion_Resorte.iam'
    if dst.exists():doc=app.Documents.Open(str(dst),True)
    else:
        doc=app.Documents.Add(12291,app.FileManager.GetTemplateFile(12291),True);doc.SaveAs(str(dst),False)
    doc.Activate();print('PREPARADO',doc.FullFileName)
finally:app.SilentOperation=old
