from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
exec(compile((ROOT/'Parte 7 - Gripper/Calculos/generador/compacto_common.py').read_text(encoding='utf-8'),'compacto_common.py','exec'))
OUT=ROOT/'gripper/Gripper_1M/Modelo_3D'
editpart('Mordaza_1L51090_Refuerzo')
box(55.75,64,-30,-21,'-h_agarre-30 mm','h_agarre+85 mm','Nervio_lateral_negativo')
box(55.75,64,21,30,'-h_agarre-30 mm','h_agarre+85 mm','Nervio_lateral_positivo')
finish('Mordaza_1L51090_Refuerzo',desc='Mordaza prolongada con nervios; geometria y resistencia preliminares')
source=OUT/'Gripper_1_millon_Experimental.iam';d=app.Documents.Open(str(source),True)
dest=OUT/'Gripper_1_millon_Nervios_Experimental.iam';d.SaveAs(str(dest),True)
d=app.Documents.Open(str(dest),True);ac=d.ComponentDefinition
for name in ('Dedo_aluminio_derecho','Dedo_aluminio_izquierdo'):ac.Occurrences.ItemByName(name).Replace(str(OUT/'Mordaza_1L51090_Refuerzo.ipt'),False)
d.Update2(True);auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
checks=[]
for stroke in (0,3,6):
 ac.Parameters.Item('Carrera_Apertura').Expression=str(stroke)+' mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
 c=app.TransientObjects.CreateObjectCollection()
 for i in range(1,ac.Occurrences.Count+1):c.Add(ac.Occurrences.Item(i))
 hits=ac.AnalyzeInterference(c);pairs=[]
 for j in range(1,hits.Count+1):
  p=hits.Item(j);pairs.append({'a':p.OccurrenceOne.Name,'b':p.OccurrenceTwo.Name,'volumen_cm3':p.Volume})
 checks.append({'carrera_mm':stroke,'pares':pairs})
ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
ac.Occurrences.ItemByName('Resorte_compresion').Definition.Document.Save2(False);d.Save2(False)
(OUT.parent/'Verificaciones/Interferencias_con_nervios.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print('NERVIOS',json.dumps(checks))
