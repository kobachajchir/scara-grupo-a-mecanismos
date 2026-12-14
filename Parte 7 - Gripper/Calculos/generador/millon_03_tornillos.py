from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
exec(compile((ROOT/'Parte 7 - Gripper/Calculos/generador/compacto_common.py').read_text(encoding='utf-8'),'compacto_common.py','exec'))
OUT=ROOT/'gripper/Gripper_1M/Modelo_3D'
editpart('Mordaza_1L51090')
cd.Features.Item('Fijacion_zapata').Delete()
s=sk('YZ',41.5,'sk_Fijacion_zapata_revisada')
for y in [-15,15]:circle(s,y,-P['h_agarre']/2-30,4.5)
ext(s,14.25,'Fijacion_zapata_revisada',20482);finish('Mordaza_1L51090')
d=app.Documents.Open(str(OUT/'Gripper_1_millon_Experimental.iam'),True);d.Update2(True)
ac=d.ComponentDefinition;auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
checks=[]
for stroke in (0,3,6):
 ac.Parameters.Item('Carrera_Apertura').Expression=str(stroke)+' mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
 c=app.TransientObjects.CreateObjectCollection()
 for i in range(1,ac.Occurrences.Count+1):c.Add(ac.Occurrences.Item(i))
 found=ac.AnalyzeInterference(c);pairs=[]
 for j in range(1,found.Count+1):
  p=found.Item(j);pairs.append({'a':p.OccurrenceOne.Name,'b':p.OccurrenceTwo.Name,'volumen_cm3':p.Volume})
 checks.append({'carrera_mm':stroke,'pares':pairs})
ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
ac.Occurrences.ItemByName('Resorte_compresion').Definition.Document.Save2(False);d.Save2(False)
(OUT.parent/'Verificaciones/Interferencias_modelo_1M_revisado.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print('INTERFERENCIAS',json.dumps(checks))
