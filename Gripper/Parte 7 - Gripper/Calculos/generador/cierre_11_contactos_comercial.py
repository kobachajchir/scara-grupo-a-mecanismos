from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
exec(compile((ROOT/'Parte 7 - Gripper/Calculos/generador/compacto_common.py').read_text(encoding='utf-8'),'compacto_common.py','exec'))
OUT=ROOT/'gripper/Verificaciones/Revision_Refuerzo'
d=app.Documents.Open(str(OUT/'Gripper_1L38065_Experimental.iam'),True);ac=d.ComponentDefinition
auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
names=['Guia_resorte','Arandela_movil','Tirante_M8','Resorte_compresion']
data={'ocurrencias':[ac.Occurrences.Item(i).Name for i in range(1,ac.Occurrences.Count+1)],'interferencias':[]}
for s in (0,1,2,3,4,5,6):
    ac.Parameters.Item('Carrera_Apertura').Expression=str(s)+' mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
    for i,a in enumerate(names):
        for b in names[i+1:]:
            x=app.TransientObjects.CreateObjectCollection();x.Add(ac.Occurrences.ItemByName(a))
            y=app.TransientObjects.CreateObjectCollection();y.Add(ac.Occurrences.ItemByName(b))
            hits=ac.AnalyzeInterference(x,y)
            for j in range(1,hits.Count+1):data['interferencias'].append({'carrera_mm':s,'a':a,'b':b,'volumen_cm3':hits.Item(j).Volume})
ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
ac.Occurrences.ItemByName('Resorte_compresion').Definition.Document.Save2(False);d.Save2(False)
(OUT/'Contactos_internos_1L38065.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
print('CONTACTOS COMERCIAL',json.dumps(data))
