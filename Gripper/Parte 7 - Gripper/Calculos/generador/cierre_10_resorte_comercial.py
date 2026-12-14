from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
exec(compile((ROOT/'Parte 7 - Gripper/Calculos/generador/compacto_common.py').read_text(encoding='utf-8'),'compacto_common.py','exec'))
OUT=ROOT/'gripper/Verificaciones/Revision_Refuerzo'
# 1L38065: espacio nominal de catálogo, no geometría real de espiras.
bottom=57-(64-640/39.7)
newpart('Guia_1L38065_Experimental','aluminium')
ring(19.8,8.6,25,30,'Vastago_guia')
ring(51.4,8.6,55,2,'Brida_asiento')
finish('Guia_1L38065_Experimental',desc='Propuesta experimental: guia nominal Ø20 y brida Ø51,4')
newpart('Arandela_1L38065_Experimental')
ring(42,8.4,bottom-3,3,'Asiento_inferior')
finish('Arandela_1L38065_Experimental')
newpart('Tirante_1L38065_Experimental')
ring(8,0,bottom-3,110.2-(bottom-3),'Tirante_roscado')
s=sk('XY',bottom-8.3,'sk_Cabeza')
polygon(s,[(13/math.sqrt(3)*math.cos(i*math.pi/3),13/math.sqrt(3)*math.sin(i*math.pi/3)) for i in range(6)])
ext(s,5.3,'Cabeza_hexagonal')
finish('Tirante_1L38065_Experimental')
newpart('Envolvente_1L38065_Experimental')
cd.Parameters.UserParameters.AddByExpression('Carrera_Resorte','0 mm','mm')
ring(40,20,bottom,str(57-bottom)+' mm-Carrera_Resorte','Envolvente_no_espiras')
finish('Envolvente_1L38065_Experimental',desc='ENVOLVENTE DE ESPACIO: no representa espiras ni masa reales del resorte')
d=app.Documents.Open(str(OUT/'Gripper_Refuerzo_Experimental.iam'),True)
d.SaveAs(str(OUT/'Gripper_1L38065_Experimental.iam'),True)
d=app.Documents.Open(str(OUT/'Gripper_1L38065_Experimental.iam'),True);ac=d.ComponentDefinition
for occ,part in [('Guia_resorte','Guia_1L38065_Experimental'),('Arandela_movil','Arandela_1L38065_Experimental'),('Tirante_M8','Tirante_1L38065_Experimental'),('Resorte_compresion','Envolvente_1L38065_Experimental')]:
    ac.Occurrences.ItemByName(occ).Replace(str(OUT/(part+'.ipt')),False)
d.Update2(True)
auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
checks=[]
for stroke in (0,3,6):
    ac.Parameters.Item('Carrera_Apertura').Expression=str(stroke)+' mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
    candidates=app.TransientObjects.CreateObjectCollection();others=app.TransientObjects.CreateObjectCollection()
    for i in range(1,ac.Occurrences.Count+1):
        o=ac.Occurrences.Item(i)
        (candidates if o.Name in ('Guia_resorte','Arandela_movil','Tirante_M8','Resorte_compresion') else others).Add(o)
    hits=ac.AnalyzeInterference(candidates,others);pairs=[]
    for i in range(1,hits.Count+1):
        p=hits.Item(i);pairs.append({'a':p.OccurrenceOne.Name,'b':p.OccurrenceTwo.Name,'volumen_cm3':p.Volume})
    checks.append({'carrera_mm':stroke,'pares':pairs})
ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
ac.Occurrences.ItemByName('Resorte_compresion').Definition.Document.Save2(False);d.Save2(False)
(OUT/'Interferencias_1L38065.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print('COMERCIAL_EXPERIMENTAL bottom',bottom,'interferencias',json.dumps(checks))
