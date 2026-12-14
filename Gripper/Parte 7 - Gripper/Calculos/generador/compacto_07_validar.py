exec(compile(open(__file__.replace('compacto_07_validar.py','compacto_common.py'),encoding='utf-8').read(),'compacto_common.py','exec'))
assembly=app.Documents.ItemByName(str(MODELROOT/'Gripper_GrupoA_Compacto.iam'))
ac=assembly.ComponentDefinition
auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
allparts=app.TransientObjects.CreateObjectCollection()
for i in range(1,ac.Occurrences.Count+1):allparts.Add(ac.Occurrences.Item(i))
result={}
for stroke in [0,1.5,3,4.5,6]:
    ac.Parameters.Item('Carrera_Apertura').Expression=str(stroke)+' mm'
    auto.RunRule(assembly,'Movimiento_Compacto')
    assembly.Update2(True)
    rs=ac.AnalyzeInterference(allparts)
    records=[]
    for i in range(1,rs.Count+1):
        r=rs.Item(i)
        if r.Volume*1000>1e-4:records.append({'pieza1':r.OccurrenceOne.Name,'pieza2':r.OccurrenceTwo.Name,'volumen_mm3':r.Volume*1000})
    result[str(stroke)]=records
    print('CARRERA',stroke,'INTERFERENCIAS',json.dumps(records))
(OUT/'interferencias_iniciales.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
ac.Parameters.Item('Carrera_Apertura').Expression='0 mm'
auto.RunRule(assembly,'Movimiento_Compacto')
assembly.Update2(True);assembly.Save2(True)
# True lateral view along the X axis, without changing the load diameter.
c=app.ActiveView.Camera;c.Eye=tg.CreatePoint(65,0,12);c.Target=tg.CreatePoint(0,0,10);c.UpVector=tg.CreateUnitVector(0,0,1);c.Fit();c.Apply()
app.ActiveView.SaveAsBitmap(str(CAP/'Compacto_Lateral.png'),1400,1400)
