from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
exec(compile((ROOT/'Parte 7 - Gripper/Calculos/generador/compacto_common.py').read_text(encoding='utf-8'),'compacto_common.py','exec'))
OUT=ROOT/'gripper/Verificaciones/Revision_Refuerzo'
source=(GEN/'compacto_03_accionamiento.py').read_text(encoding='utf-8')
section="newpart('Tuerca_Apoyo_Cono_M8')"+source.split("newpart('Tuerca_Apoyo_Cono_M8')",1)[1].split("newpart('Contratuerca_M8')",1)[0]
section=section.replace("ring(24,6.8,","ring(20,6.8,")
exec(compile(section,'tuerca_revisada','exec'))
d=app.Documents.Open(str(OUT/'Gripper_Refuerzo_Experimental.iam'),True);ac=d.ComponentDefinition
ac.Occurrences.ItemByName('Tuerca_apoyo_diafragma').Replace(str(OUT/'Tuerca_Apoyo_Cono_M8.ipt'),False);d.Update2(True)
auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation;checks=[]
for s in (0,3,6):
 ac.Parameters.Item('Carrera_Apertura').Expression=str(s)+' mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
 c=app.TransientObjects.CreateObjectCollection();other=app.TransientObjects.CreateObjectCollection()
 for i in range(1,ac.Occurrences.Count+1):
  o=ac.Occurrences.Item(i);(c if o.Name.startswith('Lengueta_acero_') or o.Name in ('Cono_desbloqueo','Tuerca_apoyo_diafragma') else other).Add(o)
 r=ac.AnalyzeInterference(c,other);pairs=[]
 for i in range(1,r.Count+1):
  p=r.Item(i);pairs.append({'a':p.OccurrenceOne.Name,'b':p.OccurrenceTwo.Name,'volumen_cm3':p.Volume})
 checks.append({'carrera_mm':s,'pares':pairs})
ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True);ac.Occurrences.ItemByName('Resorte_compresion').Definition.Document.Save2(False);d.Save2(False)
(OUT/'Interferencias_revision.json').write_text(json.dumps(checks,indent=2),encoding='utf-8');print('INTERFERENCIAS',json.dumps(checks))
