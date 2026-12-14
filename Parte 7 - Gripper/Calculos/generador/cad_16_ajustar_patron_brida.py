exec(compile(open(__file__.replace('cad_16_ajustar_patron_brida.py','cad_common.py'),encoding='utf-8').read(),'cad_common.py','exec'))
silent=app.SilentOperation
app.SilentOperation=True
try:
    for file,feature,z,depth in [('Adaptador_Brida_Z','Tirantes_tapa',ZT,18),('Tapa_Captura_Brida_Z','Fijacion_tapa',ZT+18,6)]:
        editpart(file)
        cd.Features.Item(feature).Delete()
        holes([(32,0),(0,32),(-32,0),(0,-32)],5.5,z,depth,feature+'_PCD64_ejes')
        savepart(file)
    for filename in ['Gripper_GrupoA.iam','Gripper_GrupoA_Abierto.iam']:
        a=app.Documents.Open(str(OUT/filename),False)
        ac=a.ComponentDefinition
        for i in range(1,ac.Occurrences.Count+1):
            o=ac.Occurrences.Item(i)
            if o.Name.startswith(('T_M5_brida','N_M5_brida')):
                m=o.Transformation
                x,y=m.Cell(1,4)*10,m.Cell(2,4)*10
                nx,ny=(x-y)/math.sqrt(2),(x+y)/math.sqrt(2)
                m.SetTranslation(tg.CreateVector(nx/10,ny/10,m.Cell(3,4)),False)
                o.Transformation=m
        a.Update2(True)
        a.Save2(True)
        if filename.endswith('Abierto.iam'): a.Close(True)
    main=app.Documents.ItemByName(str(OUT/'Gripper_GrupoA.iam'))
    ac=main.ComponentDefinition
    group=app.TransientObjects.CreateObjectCollection()
    for i in range(1,ac.Occurrences.Count+1):group.Add(ac.Occurrences.Item(i))
    rs=ac.AnalyzeInterference(group)
    records=[]
    bad=[]
    for i in range(1,rs.Count+1):
        r=rs.Item(i)
        if r.Volume*1000<1e-4:continue
        a,b=r.OccurrenceOne.Name,r.OccurrenceTwo.Name
        fixed,bolt=(a,b) if b.startswith('T_') else (b,a)
        expected=(fixed.startswith('N_M8_Festo') and bolt.startswith('T_M8_Festo')) or (fixed.startswith('N_M5_brida') and bolt.startswith('T_M5_brida')) or (fixed.startswith('Lateral') and bolt.startswith(('T_M5_base','T_M5_tapa'))) or (fixed=='Placa_cilindro' and bolt.startswith('T_M5_placa')) or (fixed=='Asiento_fijo' and bolt.startswith('T_M4_guia'))
        item={'pieza1':a,'pieza2':b,'volumen_mm3':r.Volume*1000,'tipo':'solape_rosca_simplificada' if expected else 'interferencia_no_prevista'}
        records.append(item)
        if not expected:bad.append(item)
    (OUT/'interferencias_con_tornilleria.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
    print('SOLAPES_ROSCAS',len(records)-len(bad),'INTERFERENCIAS_NO_PREVISTAS',bad)
    mount=app.Documents.ItemByName(str(OUT/'Montaje_Gripper_Eje_Z.iam'))
    mc=mount.ComponentDefinition
    mc.Document.Update2(True)
    set1=app.TransientObjects.CreateObjectCollection();set2=app.TransientObjects.CreateObjectCollection()
    set1.Add(mc.Occurrences.Item(1));set2.Add(mc.Occurrences.Item(2))
    ri=mc.AnalyzeInterference(set1,set2)
    print('INTERFERENCIA_ENTRE_GRIPPER_Y_EJE_Z',ri.Count)
    (OUT/'verificacion_montaje_eje_Z.json').write_text(json.dumps({'interferencias_entre_gripper_y_eje':ri.Count}),encoding='utf-8')
    mount.Save2(True)
finally:
    app.SilentOperation=silent
