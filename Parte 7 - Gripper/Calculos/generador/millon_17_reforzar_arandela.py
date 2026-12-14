from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
exec(compile((ROOT/'Parte 7 - Gripper/Calculos/generador/compacto_common.py').read_text(encoding='utf-8'),'compacto_common.py','exec'))
OUT=ROOT/'gripper/Gripper_1M/Modelo_3D';bottom=55-(89-640/56.6)
editpart('Arandela_1L51090_Refuerzo')
ring(52,16,bottom-6,3,'Refuerzo_anular_inferior')
finish('Arandela_1L51090_Refuerzo',desc='Arandela anular reforzada: centro rebajado para cabeza del tirante; pendiente de contacto y fatiga')
src=OUT/'Gripper_1_millon_Nervios_Experimental.iam';d=app.Documents.Open(str(src),True)
dst=OUT/'Gripper_1_millon_Refuerzo_Experimental.iam';d.SaveAs(str(dst),True)
d=app.Documents.Open(str(dst),True);ac=d.ComponentDefinition;ac.Occurrences.ItemByName('Arandela_movil').Replace(str(OUT/'Arandela_1L51090_Refuerzo.ipt'),False);d.Update2(True)
auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation;checks=[]
for s in (0,3,6):
 ac.Parameters.Item('Carrera_Apertura').Expression=str(s)+' mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
 c=app.TransientObjects.CreateObjectCollection();others=app.TransientObjects.CreateObjectCollection()
 for i in range(1,ac.Occurrences.Count+1):
  o=ac.Occurrences.Item(i);(c if o.Name=='Arandela_movil' else others).Add(o)
 found=ac.AnalyzeInterference(c,others);pairs=[]
 for i in range(1,found.Count+1):
  x=found.Item(i);pairs.append({'a':x.OccurrenceOne.Name,'b':x.OccurrenceTwo.Name,'volumen_cm3':x.Volume})
 checks.append({'carrera_mm':s,'pares':pairs})
ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True);ac.Occurrences.ItemByName('Resorte_compresion').Definition.Document.Save2(False);d.Save2(False)
(OUT.parent/'Verificaciones/Interferencias_arandela_reforzada.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print('ARANDELA_REFORZADA',json.dumps(checks))
