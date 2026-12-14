from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'gripper/Gripper_1M';F=O/'Videos/Fotogramas_Corte';F.mkdir(exist_ok=True);M=O/'Modelo_3D'
src=app.Documents.Open(str(M/'Gripper_1_millon_Refuerzo_Experimental.iam'),False)
sp=app.Documents.Open(str(M/'Envolvente_1L51090.ipt'),False);springfile=O/'Videos/Envolvente_Video.ipt';sp.SaveAs(str(springfile),True)
scene_path=O/'Videos/Escena_Corte_1M.iam';src.SaveAs(str(scene_path),True)
d=app.Documents.Open(str(scene_path),True);ac=d.ComponentDefinition
ac.Occurrences.ItemByName('Resorte_compresion').Replace(str(springfile),False);d.Update2(True)
rep=ac.RepresentationsManager.DesignViewRepresentations.Add('Corte_1M_A_A');rep.Activate()
tg=app.TransientGeometry;rep.SetSectionView(110850,tg.CreatePlane(tg.CreatePoint(0,0,0),tg.CreateVector(0,1,0)))
d.Activate();c=app.ActiveView.Camera;c.Eye=tg.CreatePoint(26,-65,20);c.Target=tg.CreatePoint(0,0,12);c.UpVector=tg.CreateUnitVector(0,0,1);c.Fit();c.Apply()
auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
for i in range(13):
 ac.Parameters.Item('Carrera_Apertura').Expression=str(i*.5)+' mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
 app.ActiveView.SaveAsBitmap(str(F/f'{i:03}.png'),900,900)
ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
ac.Occurrences.ItemByName('Resorte_compresion').Definition.Document.Save2(False);d.Save2(False)
print('FOTOGRAMAS_CORTE',len(list(F.glob('*.png'))))
