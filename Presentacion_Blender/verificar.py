import bpy
from mathutils import Vector
for sn in ['01_Conjunto_montado','02_Gripper_sujetando']:
 sc=bpy.data.scenes[sn]
 print(sn)
 for o in sc.objects:
  if o.type=='MESH' and 'Suelo' not in o.name:
   vv=[o.matrix_world@Vector(v) for v in o.bound_box]
   if sn.startswith('01') or 'Carga' in o.name or 'Dedo' in o.name:print(o.name,[[round(min(v[i] for v in vv),4),round(max(v[i] for v in vv),4)] for i in range(3)])
