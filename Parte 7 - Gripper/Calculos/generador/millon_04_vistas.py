from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'gripper/Gripper_1M';model=O/'Modelo_3D';cap=O/'Documentacion';cap.mkdir(exist_ok=True)
d=app.Documents.Open(str(model/'Gripper_1_millon_Experimental.iam'),True);d.Activate();ac=d.ComponentDefinition
auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
tg=app.TransientGeometry;c=app.ActiveView.Camera;c.Eye=tg.CreatePoint(42,-55,30);c.Target=tg.CreatePoint(0,0,12);c.UpVector=tg.CreateUnitVector(0,0,1);c.Fit();c.Apply()
rows=[]
for stroke in range(7):
 ac.Parameters.Item('Carrera_Apertura').Expression=str(stroke)+' mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
 names=['Dedo_aluminio_derecho','Dedo_aluminio_izquierdo','Zapata_acero_derecho','Zapata_acero_izquierdo','Tirante_M8','Resorte_compresion','Carga_GrupoA']
 coords={}
 for name in names:
  o=ac.Occurrences.ItemByName(name);v=o.Transformation.Translation;coords[name]=[v.X*10,v.Y*10,v.Z*10]
 rows.append({'carrera_mm':stroke,'traslaciones_mm':coords})
 if stroke in (0,6):app.ActiveView.SaveAsBitmap(str(cap/('Modelo_1M_cerrado.png' if stroke==0 else 'Modelo_1M_abierto.png')),1400,1500)
ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
ac.Occurrences.ItemByName('Resorte_compresion').Definition.Document.Save2(False);d.Save2(False)
(O/'Verificaciones/Recorrido_1M.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
refs=[]
for i in range(1,d.AllReferencedDocuments.Count+1):
 p=Path(d.AllReferencedDocuments.Item(i).FullFileName);refs.append({'path':str(p),'existe':p.exists(),'en_modelo':p.parent==model})
(O/'Verificaciones/Referencias_modelo.json').write_text(json.dumps(refs,indent=2),encoding='utf-8')
print('RECORRIDO',json.dumps(rows),'REFERENCIAS_FUERA',[r for r in refs if not r['en_modelo']])
