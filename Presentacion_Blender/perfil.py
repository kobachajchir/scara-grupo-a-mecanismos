import json,math
from pathlib import Path
j=json.loads(Path('Presentacion_Blender/geometria.json').read_text())
for k,ms in j['meshes'].items():
 if Path(k).name in ['Caja_Reductora.ipt','Carcasa.ipt']:
  v=ms[0]['v'];bins={}
  for i in range(0,len(v),3):
   x,y,z=v[i:i+3];key=round(z,1);bins[key]=max(bins.get(key,0),math.hypot(x,y))
  print(Path(k).name,sorted(bins.items()))
