exec(compile(open(__file__.replace('compacto_09_verificacion.py','compacto_common.py'),encoding='utf-8').read(),'compacto_common.py','exec'))
for name in ['Arandela_Precarga_Compacta','Tope_Apertura_6mm','Acople_M12_M8_Compacto']:
    editpart(name)
    for i in range(1,dd.Materials.Count+1):
        m=dd.Materials.Item(i)
        if '6061' in m.Name and 'alumin' in m.Name.lower():cd.Material=m;break
    finish(name,desc=name+' aluminio 6061 T6')
a=app.Documents.ItemByName(str(MODELROOT/'Gripper_GrupoA_Compacto.iam'));ac=a.ComponentDefinition
auto=app.ApplicationAddIns.ItemById('{3BDD8D79-2179-4B11-8A5A-257B1C0263AC}').Automation
group=app.TransientObjects.CreateObjectCollection()
for i in range(1,ac.Occurrences.Count+1):group.Add(ac.Occurrences.Item(i))
verification={}
for stroke in [0,1.5,3,4.5,6]:
    ac.Parameters.Item('Carrera_Apertura').Expression=str(stroke)+' mm'
    auto.RunRule(a,'Movimiento_Compacto');a.Update2(True)
    results=ac.AnalyzeInterference(group);expected=[];bad=[]
    for i in range(1,results.Count+1):
        r=results.Item(i)
        if r.Volume*1000<1e-4:continue
        n1,n2=r.OccurrenceOne.Name,r.OccurrenceTwo.Name
        names={n1,n2}
        threaded=(('Tirante_M8' in names) and bool(names & {'Tuerca_apoyo_diafragma','Contratuerca_apoyo'})) or (any(n.startswith('T_Festo_') for n in names) and any(n.startswith('N_Festo_') for n in names)) or (any(n.startswith('T_Brida_') for n in names) and any(n.startswith('N_Brida_') for n in names)) or (any(n.startswith('T_Guia_') for n in names) and 'Soporte_Aluminio' in names) or (any(n.startswith('T_Lengueta_') for n in names) and any(n.startswith('Lengueta_acero_') for n in names)) or (any(n.startswith('T_Zapata_') for n in names) and any(n.startswith('Zapata_acero_') for n in names))
        row={'pieza1':n1,'pieza2':n2,'volumen_mm3':r.Volume*1000}
        (expected if threaded else bad).append(row)
    sr=ac.Occurrences.ItemByName('Resorte_compresion').RangeBox
    verification[str(stroke)]={'interferencias_no_previstas':bad,'solapes_roscas':len(expected),'altura_resorte_mm':(sr.MaxPoint.Z-sr.MinPoint.Z)*10,'apertura_por_lado_mm':stroke*T}
    print('CARRERA',stroke,'CHOQUES',bad,'SOLAPES_ROSCAS',len(expected))
(OUT/'Verificacion_Compacto.json').write_text(json.dumps(verification,indent=2),encoding='utf-8')
ac.Parameters.Item('Carrera_Apertura').Expression='0 mm';auto.RunRule(a,'Movimiento_Compacto');a.Update2(True)
mass=[];total=0
for i in range(1,ac.Occurrences.Count+1):
    o=ac.Occurrences.Item(i);m=o.Definition.MassProperties.Mass
    if o.Name!='Carga_GrupoA':total+=m
    mass.append({'nombre':o.Name,'archivo':o.Definition.Document.FullFileName,'masa_kg':m,'referencia':o.Name=='Carga_GrupoA'})
report={'masa_gripper_sin_carga_kg':total,'masa_eje_Z_kg':.618040810351713,'masa_eje_y_gripper_kg':total+.618040810351713,'numero_componentes':ac.Occurrences.Count,'componentes':mass,'masa_anterior_kg':5.317437608119993}
(OUT/'Lista_Piezas_y_Masas.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
a.Save2(True)
print('MASA_COMPACTO',total,'CARGA',ac.Occurrences.ItemByName('Carga_GrupoA').Definition.Material.Density)
