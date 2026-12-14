exec(compile(open(__file__.replace('cad_12_corregir_recorrido.py','cad_common.py'),encoding='utf-8').read(),'cad_common.py','exec'))
silent=app.SilentOperation
app.SilentOperation=True
try:
    editpart('Placa_Actuador')
    holes([(0,0)],26.5,ZP,8,'Paso_acople_durante_apertura')
    savepart('Placa_Actuador')
    editpart('Mordaza_GrupoA')
    s=sk('XZ',-8,'sk_Alivio_tangente_interior')
    polygon(s,[(0,ZC-2),(-(27+2*T),ZC-2),(-(27-30*T),ZC+30),(0,ZC+30)])
    ext(s,16,'Cara_plana_tangente_al_cono',20482)
    savepart('Mordaza_GrupoA')
    # Align all CAD copies of the published parameters with the final calculation.
    for path in OUT.glob('*.ipt'):
        d=app.Documents.Open(str(path),False)
        ps=d.ComponentDefinition.Parameters
        try: ps.Item('L0_resorte').Expression='130 mm'
        except Exception: pass
        try: ps.Item('L_brazo').Expression='144.9123281164 mm'
        except Exception: pass
        d.Save()
        d.Close(True)
    assembly=app.Documents.ItemByName(str(OUT/'Gripper_GrupoA.iam'))
    ac=assembly.ComponentDefinition
    group=app.TransientObjects.CreateObjectCollection()
    for i in range(1,ac.Occurrences.Count+1):
        o=ac.Occurrences.Item(i)
        if not o.Name.startswith(('T_','N_')): group.Add(o)
    validation={}
    addin=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}')
    for stroke in [0,3,6,9,12]:
        ac.Parameters.Item('Carrera_Apertura').Expression=str(stroke)+' mm'
        addin.Automation.RunRule(assembly,'Movimiento_del_gripper')
        assembly.Update2(True)
        rs=ac.AnalyzeInterference(group)
        rows=[]
        for i in range(1,rs.Count+1):
            r=rs.Item(i)
            if r.Volume*1000>1e-4: rows.append({'pieza1':r.OccurrenceOne.Name,'pieza2':r.OccurrenceTwo.Name,'volumen_mm3':r.Volume*1000})
        rb=ac.Occurrences.ItemByName('Resorte_compresion').RangeBox
        validation[str(stroke)]={'interferencias':rows,'altura_resorte_mm':(rb.MaxPoint.Z-rb.MinPoint.Z)*10,'apertura_derecha_mm':ac.Occurrences.ItemByName('Mordaza_derecha').Transformation.Cell(1,4)*10}
        print('CARRERA',stroke,'INTERFERENCIAS',rows,'ALTURA_RESORTE',validation[str(stroke)]['altura_resorte_mm'])
    (OUT/'verificacion_movimiento.json').write_text(json.dumps(validation,indent=2),encoding='utf-8')
    ac.Parameters.Item('Carrera_Apertura').Expression='0 mm'
    addin.Automation.RunRule(assembly,'Movimiento_del_gripper')
    assembly.Update2(True)
    assembly.Save2(True)
finally:
    app.SilentOperation=silent
