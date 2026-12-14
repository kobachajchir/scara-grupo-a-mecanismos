import bpy
from pathlib import Path
from mathutils import Vector
s=bpy.data.scenes['04_Gripper_por_agarrar'];bpy.context.window.scene=s;bpy.context.view_layer.update()
s.objects['Suelo_estudio.003'].location.z=-.16071673
for cam in [o for o in s.objects if o.type=='CAMERA']:
 cam.location.z-=.0475;cam.data.ortho_scale*=1.22
out=Path(bpy.data.filepath).parent
for cam in [o for o in s.objects if o.type=='CAMERA']:
 s.camera=cam;s.render.filepath=str(out/'Fotos'/f'{s.name}_{cam.name.split(".")[0]}.png');bpy.ops.render.render(write_still=True)
s.camera=next(o for o in s.objects if o.type=='CAMERA' and 'Isometrica' in o.name)
bpy.context.window.scene=bpy.data.scenes['01_Conjunto_montado'];bpy.ops.wm.save_as_mainfile(filepath=str(out/'Montajes_Presentacion.blend'));print('CARGA VISIBLE Y GUARDADA')
