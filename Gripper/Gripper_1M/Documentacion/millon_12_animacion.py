from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];O=ROOT/'gripper/Gripper_1M';F=O/'Videos/Fotogramas';F.mkdir(exist_ok=True)
d=app.Documents.Open(str(O/'Modelo_3D/Gripper_1_millon_Nervios_Experimental.iam'),True);d.Activate();ac=d.ComponentDefinition
auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
tg=app.TransientGeometry;c=app.ActiveView.Camera;c.Eye=tg.CreatePoint(42,-55,30);c.Target=tg.CreatePoint(0,0,12);c.UpVector=tg.CreateUnitVector(0,0,1);c.Fit();c.Apply()
for index in range(13):
 stroke=index*.5;ac.Parameters.Item('Carrera_Apertura').Expression=str(stroke)+' mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
 app.ActiveView.SaveAsBitmap(str(F/f'{index:03}.png'),900,900)
ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';auto.RunRule(d,'Movimiento_Compacto');d.Update2(True)
ac.Occurrences.ItemByName('Resorte_compresion').Definition.Document.Save2(False);d.Save2(False)
print('FOTOGRAMAS',len(list(F.glob('*.png'))))
