import bpy
from pathlib import Path
out=Path(bpy.data.filepath).parent
sc=bpy.data.scenes['01_Conjunto_montado'];sc.objects['Carcasa_planetario'].location.z=.335;sc.objects['Eje_salida_montado'].location.z=.370
for cam in [o for o in sc.objects if o.type=='CAMERA']:cam.data.ortho_scale=.62
for s in bpy.data.scenes:
 if s.name[:2] not in ['01','02','03','04']:continue
 bpy.context.window.scene=s
 s.render.engine='BLENDER_EEVEE_NEXT';s.eevee.taa_render_samples=64;s.eevee.shadow_pool_size='16';s.render.resolution_x=1400;s.render.resolution_y=1400
 for cam in sorted([o for o in s.objects if o.type=='CAMERA'],key=lambda o:o.name):
  s.camera=cam;s.render.filepath=str(out/'Fotos'/f'{s.name}_{cam.name.split(".")[0]}.png');bpy.ops.render.render(write_still=True)
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and 'Isometrica' in o.name)
bpy.context.window.scene=sc
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Montajes_Presentacion.blend'))
print('16 FOTOS LISTAS')
