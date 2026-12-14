exec(compile(open(__file__.replace('cad_11_verificacion_final.py','cad_common.py'),encoding='utf-8').read(),'cad_common.py','exec'))
assembly=app.Documents.ItemByName(str(OUT/'Gripper_GrupoA.iam'))
ac=assembly.ComponentDefinition
was_silent=app.SilentOperation
app.SilentOperation=True
try:
    # Radius at the finger root and clearance for the new root radius.
    editpart('Mordaza_GrupoA')
    edges=app.TransientObjects.CreateEdgeCollection()
    for i in range(1,cd.SurfaceBodies.Item(1).Edges.Count+1):
        e=cd.SurfaceBodies.Item(1).Edges.Item(i)
        try:
            p0,p1=e.StartVertex.Point,e.StopVertex.Point
            mx=(p0.X+p1.X)*5
            mz=(p0.Z+p1.Z)*5
            if abs(mx-43.75)<.001 and abs(mz-J)<.001 and p0.DistanceTo(p1)>5.9: edges.Add(e)
        except Exception: pass
    if edges.Count:
        f=cd.Features.FilletFeatures.AddSimple(edges,.2)
        f.Name='Radio_R2_en_codo'
        print('RADIO_CODO_R2',edges.Count)
    else: print('RADIO_CODO_NO_IDENTIFICADO')
    savepart('Mordaza_GrupoA')
    editpart('Placa_Asiento_Resorte')
    for side in [-1,1]:
        xx=sorted([side*41.55,side*43.55])
        box(xx[0],xx[1],-30.2,30.2,'L1_resorte + 10 mm',8,'Juego_radio_codo_'+str(side),20482)
    savepart('Placa_Asiento_Resorte')
    # Tag the material specification without claiming an FEM validation.
    for n in ['Mordaza_GrupoA','Cono_Bloqueo','Cono_Desbloqueo']:
        d=app.Documents.ItemByName(str(OUT/(n+'.ipt')))
        d.PropertySets.Item('Design Tracking Properties').Item('Description').Value=n+' - especificacion acero SAE 1045'
        d.Save()
    up=ac.Parameters.UserParameters
    validation={}
    group=app.TransientObjects.CreateObjectCollection()
    for i in range(1,ac.Occurrences.Count+1):
        o=ac.Occurrences.Item(i)
        if not o.Name.startswith(('T_','N_')): group.Add(o)
    for svalue in [0,3,6,9,12]:
        up.Item('Carrera_Apertura').Expression=str(svalue)+' mm'
        # Explicitly invoke the same rule also used by the interactive model.
        addin=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}')
        addin.Automation.RunRule(assembly,'Movimiento_del_gripper')
        assembly.Update2(True)
        results=ac.AnalyzeInterference(group)
        records=[]
        for i in range(1,results.Count+1):
            r=results.Item(i)
            if r.Volume*1000>1e-4: records.append({'pieza1':r.OccurrenceOne.Name,'pieza2':r.OccurrenceTwo.Name,'volumen_mm3':r.Volume*1000})
        spring=ac.Occurrences.ItemByName('Resorte_compresion')
        rb=spring.RangeBox
        validation[str(svalue)]={'interferencias':records,'altura_resorte_mm':(rb.MaxPoint.Z-rb.MinPoint.Z)*10,'apertura_derecha_mm':ac.Occurrences.ItemByName('Mordaza_derecha').Transformation.Cell(1,4)*10,'z_tope_movil_mm':ac.Occurrences.ItemByName('Cono_exterior').RangeBox.MaxPoint.Z*10}
        print('CARRERA',svalue,'INTERFERENCIAS',json.dumps(records),'L_RESORTE',validation[str(svalue)]['altura_resorte_mm'])
    (OUT/'verificacion_movimiento.json').write_text(json.dumps(validation,indent=2),encoding='utf-8')
    up.Item('Carrera_Apertura').Expression='0 mm'
    addin.Automation.RunRule(assembly,'Movimiento_del_gripper')
    assembly.Update2(True)
    assembly.Save2(True)
    print('GUARDADO_FINAL',assembly.FullFileName)
finally:
    app.SilentOperation=was_silent
