import json,math
from pathlib import Path
j=json.loads(Path('Presentacion_Blender/geometria.json').read_text())
def ident():return [[int(i==k) for k in range(4)] for i in range(4)]
def mul(a,b):return [[sum(a[i][k]*b[k][l] for k in range(4)) for l in range(4)] for i in range(4)]
def walk(rows,m=ident()):
 for o in rows:
  a=mul(m,o['matrix'])
  if 'children'in o:walk(o['children'],a)
  else:
   vv=[]
   for part in j['meshes'][o['mesh']]:
    v=part['v']
    for k in range(0,len(v),3):vv.append([sum(a[i][l]*v[k+l] for l in range(3))+a[i][3] for i in range(3)])
   print(o['name'],Path(o['mesh']).name,[[round(min(v[i] for v in vv),3),round(max(v[i] for v in vv),3)] for i in range(3)])
walk(j['scenes']['Caja_Planetaria.iam']['children'])
for key,parts in j['meshes'].items():
 if Path(key).name in ['Brida_Brazo.ipt','Porta_Planetarios.ipt','Eje3.ipt','Carcasa.ipt','Caja_Reductora.ipt']:
  print('\nLOCAL',Path(key).name)
  zs={}
  for p in parts:
   v=p['v']
   for i in range(0,len(v),3):
    x,y,z=v[i:i+3];k=round(x if Path(key).name.startswith('Eje') else z,2);r=math.hypot(y,z) if Path(key).name.startswith('Eje') else math.hypot(x,y);a=zs.setdefault(k,[r,r]);a[0]=min(a[0],r);a[1]=max(a[1],r)
  print({k:[round(x,3) for x in v] for k,v in sorted(zs.items())})
