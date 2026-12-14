from pathlib import Path
import json,math
ROOT=Path(__file__).resolve().parents[3]
exec(compile((ROOT/'Parte 7 - Gripper/Calculos/generador/compacto_common.py').read_text(encoding='utf-8'),'compacto_common.py','exec'))
OUT=ROOT/'gripper/Gripper_1M/Modelo_3D'
bottom=55-(89-640/56.6)
assembly=OUT/'Gripper_1L38065_V2.iam';d=app.Documents.Open(str(assembly),True);d.Close(True);d=app.Documents.Open(str(assembly),True)
ac=d.ComponentDefinition
for i in range(1,ac.Occurrences.Count+1):
 o=ac.Occurrences.Item(i);file=OUT/Path(o.Definition.Document.FullFileName).name
 if o.Name=='Guia_resorte':file=OUT/'Guia_1L51090.ipt'
 elif o.Name=='Arandela_movil':file=OUT/'Arandela_1L51090.ipt'
 elif o.Name=='Tirante_M8':file=OUT/'Tirante_1L51090.ipt'
 elif o.Name=='Resorte_compresion':file=OUT/'Envolvente_1L51090.ipt'
 elif o.Name.startswith('Dedo_aluminio_'):file=OUT/'Mordaza_1L51090.ipt'
 assert file.is_file(),str(file)
 o.Replace(str(file),False)
for i in range(1,ac.Occurrences.Count+1):
 o=ac.Occurrences.Item(i);n=o.Name
 if n=='Carga_GrupoA' or n.startswith(('Zapata_acero_','T_Zapata_','W_Zapata_')):continue
 if o.Grounded:
  m=o.Transformation;v=m.Translation;m.SetTranslation(tg.CreateVector(v.X,v.Y,v.Z+3),False);o.Transformation=m
 else:
  con=next(ac.Constraints.Item(k) for k in range(1,ac.Constraints.Count+1) if ac.Constraints.Item(k).Name==n+'_3')
  con.Offset.Expression='Carrera_Apertura+30 mm' if n in ('Cono_bloqueo','Cono_desbloqueo','Tirante_M8','Tuerca_apoyo_diafragma','Contratuerca_apoyo','Arandela_movil','Acople','Festo_vastago','Resorte_compresion') else '30 mm'
d.Update2(True)
dest=OUT/'Gripper_1_millon_Experimental.iam';d.SaveAs(str(dest),True)
d=app.Documents.Open(str(dest),True);ac=d.ComponentDefinition
auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
checks=[]
for stroke in (0,3,6):
 ac.Parameters.Item('Carrera_Apertura').Expression=str(stroke)+' mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
 c=app.TransientObjects.CreateObjectCollection()
 for i in range(1,ac.Occurrences.Count+1):c.Add(ac.Occurrences.Item(i))
 hits=ac.AnalyzeInterference(c);pairs=[]
 for i in range(1,hits.Count+1):
  p=hits.Item(i);pairs.append({'a':p.OccurrenceOne.Name,'b':p.OccurrenceTwo.Name,'volumen_cm3':p.Volume})
 checks.append({'carrera_mm':stroke,'pares':pairs})
ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
ac.Occurrences.ItemByName('Resorte_compresion').Definition.Document.Save2(False);d.Save2(False)
(OUT.parent/'Verificaciones/Interferencias_modelo_1M.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print('MODELO_1M',str(dest),'bottom_local',bottom,'interferencias',json.dumps(checks))

