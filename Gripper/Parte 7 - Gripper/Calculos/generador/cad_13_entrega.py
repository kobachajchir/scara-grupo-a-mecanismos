exec(compile(open(__file__.replace('cad_13_entrega.py','cad_common.py'),encoding='utf-8').read(),'cad_common.py','exec'))
assembly=app.Documents.ItemByName(str(OUT/'Gripper_GrupoA.iam'))
ac=assembly.ComponentDefinition
silent=app.SilentOperation
app.SilentOperation=True
try:
    assembly.Activate()
    assembly.SelectSet.Clear()
    auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
    reps=ac.RepresentationsManager.DesignViewRepresentations
    def representation(name):
        try: v=reps.Item(name)
        except Exception: v=reps.Add(name)
        v.Activate()
        return v
    def camera(section=False):
        c=app.ActiveView.Camera
        c.Eye=tg.CreatePoint(0,-65,12) if section else tg.CreatePoint(45,-65,42)
        c.Target=tg.CreatePoint(0,0,12)
        c.UpVector=tg.CreateUnitVector(0,0,1)
        c.Perspective=False
        c.Fit()
        c.Apply()
    iso=representation('Isometrica')
    iso.SetSectionView(110852)
    camera()
    iso.AutoSaveCamera=True
    app.ActiveView.SaveAsBitmap(str(CAP/'Gripper_Cerrado_Isometrica.png'),1500,1600)
    section=representation('Corte_A_A')
    section.SetSectionView(110850,tg.CreatePlane(tg.CreatePoint(0,0,0),tg.CreateVector(0,1,0)))
    camera(True)
    section.AutoSaveCamera=True
    app.ActiveView.SaveAsBitmap(str(CAP/'Gripper_Cerrado_Corte_A_A.png'),1500,1800)
    ac.Parameters.Item('Carrera_Apertura').Expression='12 mm'
    auto.RunRule(assembly,'Movimiento_del_gripper')
    assembly.Update2(True)
    app.ActiveView.SaveAsBitmap(str(CAP/'Gripper_Abierto_Corte_A_A.png'),1500,1800)
    iso.Activate()
    camera()
    app.ActiveView.SaveAsBitmap(str(CAP/'Gripper_Abierto_Isometrica.png'),1500,1600)
    spring=ac.Occurrences.ItemByName('Resorte_compresion')
    spring.Replace(str(OUT/'Resorte_Bloqueo_Abierto.ipt'),False)
    auto.RunRule(assembly,'Movimiento_del_gripper')
    assembly.Update2(True)
    assembly.SaveAs(str(OUT/'Gripper_GrupoA_Abierto.iam'),True)
    spring.Replace(str(OUT/'Resorte_Bloqueo_Cerrado.ipt'),False)
    ac.Parameters.Item('Carrera_Apertura').Expression='0 mm'
    auto.RunRule(assembly,'Movimiento_del_gripper')
    assembly.Update2(True)
    assembly.Save2(True)
    data=[]
    total=0
    for i in range(1,ac.Occurrences.Count+1):
        o=ac.Occurrences.Item(i)
        mass=o.Definition.MassProperties.Mass
        if not o.Name.startswith('Carga'): total+=mass
        data.append({'nombre':o.Name,'archivo':o.Definition.Document.FullFileName,'masa_kg':mass,'referencia':o.Name.startswith('Carga')})
    report={'masa_gripper_sin_carga_kg':total,'masa_eje_Z_kg':.618040810351713,'masa_eje_y_gripper_kg':total+.618040810351713,'numero_componentes':ac.Occurrences.Count,'componentes':data,'resorte_masa_teorica_asignada':True,'actuador_envolvente_masa_catalogo':True}
    (OUT/'Lista_Piezas_y_Masas.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    print('MASA_GRIPPER_SIN_CARGA',total,'COMPONENTES',len(data))
    # Native STEP translator, no change of the assembly's native file name.
    translator=app.ApplicationAddIns.ItemById('{90AF7F40-0C01-11D5-8E83-0010B541CD80}')
    ctx=app.TransientObjects.CreateTranslationContext()
    ctx.Type=13059
    options=app.TransientObjects.CreateNameValueMap()
    translator.HasSaveCopyAsOptions(assembly,ctx,options)
    medium=app.TransientObjects.CreateDataMedium()
    medium.FileName=str(OUT/'Gripper_GrupoA.step')
    translator.SaveCopyAs(assembly,ctx,options,medium)
    print('STEP_EXPORTADO')
    # Read the robot's current reference graph without modifying it.
    robot=app.Documents.ItemByName(str(ROOT/'Robot_GrupoA.iam'))
    print('ROBOT_COMPONENTES',[(robot.ComponentDefinition.Occurrences.Item(i).Name,robot.ComponentDefinition.Occurrences.Item(i).Suppressed) for i in range(1,robot.ComponentDefinition.Occurrences.Count+1)])
finally:
    app.SilentOperation=silent
