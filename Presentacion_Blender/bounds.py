import json
from pathlib import Path
j=json.loads(Path('Presentacion_Blender/geometria.json').read_text())
for k,meshes in j['meshes'].items():
 if Path(k).name in ['Base_Fundacion.ipt','Caja_Reductora.ipt','Eje3.ipt','Carcasa.ipt','Carga_GrupoA.ipt']:
  v=[m['v'] for m in meshes];a=[x for v1 in v for x in zip(*[iter(v1)]*3)];print(Path(k).name,[[min(x[i] for x in a),max(x[i] for x in a)] for i in range(3)])
for o in j['scenes']['Caja_Planetaria.iam']['children'][:2]:print(o)
for o in j['scenes']['gripper']['children'][:2]:print(o['name'],o['matrix'])
