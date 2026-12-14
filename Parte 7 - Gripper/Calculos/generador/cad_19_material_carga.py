exec(compile(open(__file__.replace('cad_19_material_carga.py','cad_common.py'),encoding='utf-8').read(),'cad_common.py','exec'))
d=app.Documents.ItemByName(str(OUT/'Carga_GrupoA.ipt'))
material=d.ActiveMaterial.Duplicate('Acero_Carga_GrupoA_7_83')
material.PhysicalPropertiesAsset.Item('structural_Density').Value=7830.0
d.ActiveMaterial=material
d.ComponentDefinition.MassProperties.MassOverridden=False
d.Update2(True)
silent=app.SilentOperation
app.SilentOperation=True
try:
    d.Save()
    for name in ['Gripper_GrupoA.iam','Gripper_GrupoA_Abierto.iam']:
        a=app.Documents.Open(str(OUT/name),False)
        a.Update2(True);a.Save2(True)
    main=app.Documents.ItemByName(str(OUT/'Gripper_GrupoA.iam'))
    main.Activate()
finally:app.SilentOperation=silent
print('MATERIAL',d.ActiveMaterial.DisplayName,'DENSIDAD_G_CM3',d.ComponentDefinition.Material.Density,'MASA_KG',d.ComponentDefinition.MassProperties.Mass,'MASA_SOBRESCRITA',d.ComponentDefinition.MassProperties.MassOverridden)
