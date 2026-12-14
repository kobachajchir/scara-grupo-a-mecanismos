print('READY',app.Ready,'DOCUMENTOS',app.Documents.Count,'ACTIVO',app.ActiveDocument.DisplayName if app.ActiveDocument else None)
for i in range(1,app.Documents.Count+1):
    d=app.Documents.Item(i)
    if 'Resorte_Bloqueo' in d.DisplayName or 'Gripper_GrupoA' in d.DisplayName:
        print(d.DisplayName,d.Dirty,d.FullFileName)
        if d.DocumentType==12291:
            print('OCCS',d.ComponentDefinition.Occurrences.Count,'ASSETS',d.Assets.Count)
            print('COLORES',[(d.Assets.Item(j).DisplayName) for j in range(1,d.Assets.Count+1) if d.Assets.Item(j).DisplayName in ['Estructura_azul','Acero_mecanizado','Conos','Carga_GrupoA','Tornilleria','Resorte']])
        else:
            print('PARAMS',[(d.ComponentDefinition.Parameters.Item(j).Name,d.ComponentDefinition.Parameters.Item(j).Expression) for j in range(1,d.ComponentDefinition.Parameters.Count+1) if d.ComponentDefinition.Parameters.Item(j).Name in ['L0_resorte','Carrera_Resorte']])
