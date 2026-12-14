exec(compile(open(__file__.replace('cad_18_auditoria_entrega.py','cad_common.py'),encoding='utf-8').read(),'cad_common.py','exec'))
main=app.Documents.ItemByName(str(OUT/'Gripper_GrupoA.iam'))
status={}
silent=app.SilentOperation
app.SilentOperation=True
try:
    for name in ['Gripper_GrupoA.iam','Gripper_GrupoA_Abierto.iam']:
        d=main if name=='Gripper_GrupoA.iam' else app.Documents.Open(str(OUT/name),False)
        c=d.ComponentDefinition
        health=sorted(set(c.Constraints.Item(i).HealthStatus for i in range(1,c.Constraints.Count+1)))
        sp=c.Occurrences.ItemByName('Resorte_compresion')
        rb=sp.RangeBox
        load=c.Occurrences.ItemByName('Carga_3kg_87_5mm')
        status[name]={'componentes':c.Occurrences.Count,'restricciones':c.Constraints.Count,'salud_restricciones':health,'carrera_mm':c.Parameters.Item('Carrera_Apertura').Value*10,'altura_resorte_mm':(rb.MaxPoint.Z-rb.MinPoint.Z)*10,'masa_carga_kg':load.Definition.MassProperties.Mass,'densidad_carga_g_cm3':load.Definition.Material.Density,'masa_carga_sobrescrita':load.Definition.MassProperties.MassOverridden,'necesita_actualizacion':d.RequiresUpdate}
        print(name,status[name])
        if d is not main:d.Close(True)
    (OUT/'auditoria_entrega.json').write_text(json.dumps(status,indent=2),encoding='utf-8')
    main.Activate()
    main.ComponentDefinition.RepresentationsManager.DesignViewRepresentations.Item('Isometrica').Activate()
    main.SelectSet.Clear()
finally:app.SilentOperation=silent
