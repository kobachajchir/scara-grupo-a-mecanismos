exec(compile(open(__file__.replace('cad_14_cortes.py','cad_common.py'),encoding='utf-8').read(),'cad_common.py','exec'))
assembly=app.Documents.ItemByName(str(OUT/'Gripper_GrupoA.iam'))
assembly.Activate()
ac=assembly.ComponentDefinition
auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
v=ac.RepresentationsManager.DesignViewRepresentations.Item('Corte_A_A')
v.Activate()
v.SetSectionView(110850,tg.CreatePlane(tg.CreatePoint(0,0,0),tg.CreateVector(0,1,0)))
c=app.ActiveView.Camera
c.Eye=tg.CreatePoint(0,-65,12)
c.Target=tg.CreatePoint(0,0,12)
c.UpVector=tg.CreateUnitVector(0,0,1)
c.Fit()
c.Apply()
for stroke,label in [(0,'Cerrado'),(12,'Abierto')]:
    ac.Parameters.Item('Carrera_Apertura').Expression=str(stroke)+' mm'
    auto.RunRule(assembly,'Movimiento_del_gripper')
    assembly.Update2(True)
    app.ActiveView.SaveAsBitmap(str(CAP/('Gripper_'+label+'_Corte_A_A.png')),1500,1800)
ac.Parameters.Item('Carrera_Apertura').Expression='0 mm'
auto.RunRule(assembly,'Movimiento_del_gripper')
ac.RepresentationsManager.DesignViewRepresentations.Item('Isometrica').Activate()
silent=app.SilentOperation
app.SilentOperation=True
try: assembly.Save2(True)
finally: app.SilentOperation=silent
print('CORTES_ACTUALIZADOS')
