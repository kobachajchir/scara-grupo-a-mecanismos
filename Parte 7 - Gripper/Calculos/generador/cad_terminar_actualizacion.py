from pathlib import Path
import json
root=Path(r'C:\Users\kobac\OneDrive\Escritorio\Facultad\Mecanismos y elementos de maquinas\Trabajo Practico Integrador-20261110T200320Z-1-001\Trabajo Practico Integrador\Parte 7 - Gripper\Modelo 3D')
a=app.Documents.ItemByName(str(root/'Gripper_GrupoA.iam'))
c=a.ComponentDefinition
print('APARIENCIAS',[(c.Occurrences.Item(i).Name,c.Occurrences.Item(i).Appearance.DisplayName) for i in [1,10,20,30,40,50,59]])
print('UPDATE_REQUIRED',a.RequiresUpdate)
