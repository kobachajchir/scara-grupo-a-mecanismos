from pathlib import Path
import math,json
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'gripper/Gripper_1M';V=O/'Videos';F=V/'Fotogramas_Corte_Aire';F.mkdir(exist_ok=True)
doc=app.Documents.Open(str(V/'Escena_Corte_1M.iam'),True);doc.Activate();ac=doc.ComponentDefinition
il=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation;tg=app.TransientGeometry
airfile=V/'Aire_Camara_1M.ipt'
air=app.Documents.Add(12290,app.FileManager.GetTemplateFile(12290),False);cd=air.ComponentDefinition
cd.Parameters.UserParameters.AddByExpression('Carrera_Aire','0 mm','mm')
wp=cd.WorkPlanes.AddByPlaneAndOffset(cd.WorkPlanes.Item(3),'169.22 mm');wp.Visible=False
sk=cd.Sketches.Add(wp);sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(0,0),2.497);sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(0,0),.805)
ex=cd.Features.ExtrudeFeatures.AddByDistanceExtent(sk.Profiles.AddForSolid(),'22.46 mm + Carrera_Aire',20993,20481);ex.Name='Volumen_gas_camara_anular';sk.Visible=False
air.PropertySets.Item('Design Tracking Properties').Item('Description').Value='Visualizacion ilustrativa de aire en lado de vastago; no es pieza ni simulacion de presion.';air.SaveAs(str(airfile),False)
occ=ac.Occurrences.Add(str(airfile),tg.CreateMatrix());occ.Name='Aire_camara_vastago';occ.Grounded=True;occ.BOMStructure=51972
col=doc.Assets.Add(99073,'Generic','Gas_presurizado_1M','Aire a presion');col.Item('generic_diffuse').Value=app.TransientObjects.CreateColor(30,188,250);occ.Appearance=col
ac.Parameters.UserParameters.AddByExpression('Aire_Presurizado','0','ul');rule=il.GetRule(doc,'Movimiento_Compacto')
rule.Text=rule.Text+'\nParameter("Aire_camara_vastago", "Carrera_Aire") = Carrera_Apertura\nComponent.Visible("Aire_camara_vastago") = (Aire_Presurizado > 0.5)\nInventorVb.DocumentUpdate()\n'
doc.Activate();ac.RepresentationsManager.DesignViewRepresentations.Item('Corte_1M_A_A').Activate();checks=[]
for i in range(13):
 s=i*.5;ac.Parameters.Item('Carrera_Apertura').Expression=str(s)+' mm'
 for state in ('presion','escape'):
  ac.Parameters.Item('Aire_Presurizado').Expression='1' if state=='presion' else '0';il.RunRule(doc,'Movimiento_Compacto');doc.Update2(True)
  if i in (0,6,12) and state=='presion':
   a=app.TransientObjects.CreateObjectCollection();a.Add(ac.Occurrences.ItemByName('Aire_camara_vastago'))
   b=app.TransientObjects.CreateObjectCollection();b.Add(ac.Occurrences.ItemByName('Festo_cuerpo'));b.Add(ac.Occurrences.ItemByName('Festo_vastago'))
   hits=ac.AnalyzeInterference(a,b);checks.append({'carrera_mm':s,'interferencias':hits.Count})
  app.ActiveView.SaveAsBitmap(str(F/f'{i:03}_{state}.png'),900,900)
ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';ac.Parameters.Item('Aire_Presurizado').Expression='0';il.RunRule(doc,'Movimiento_Compacto');doc.Update2(True);air.Save2(False);doc.Save2(False)
(V/'Verificacion_aire_1M.json').write_text(json.dumps(checks,indent=2),encoding='utf-8');print('AIRE',json.dumps(checks))
