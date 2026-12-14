import bpy,math
from pathlib import Path
out=Path(bpy.data.filepath).parent
for s in bpy.data.scenes:
 if s.name[:2] not in ['01','02','03','04','05','06']:continue
 bpy.context.window.scene=s
 for ob in s.objects:
  if ob.name.startswith('Suelo_estudio'):ob.hide_render=True;ob.hide_viewport=True
  if ob.name.startswith('Eje_salida_montado'):
   extra=.17 if s.name.startswith('06') else 0;ob.rotation_euler=(0,math.pi/2,0);ob.location=(0,0,.390+extra)
  if ob.name.startswith('Brida_salida'):
   extra=.29 if s.name.startswith('06') else 0;ob.rotation_euler=(math.pi,0,0);ob.location=(0,0,.390+extra)
 s.render.film_transparent=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='8';s.render.resolution_x=1400;s.render.resolution_y=1400;s.render.resolution_percentage=100;s.render.engine='BLENDER_EEVEE_NEXT';s.eevee.taa_render_samples=64;s.eevee.shadow_pool_size='16'
 for cam in sorted([o for o in s.objects if o.type=='CAMERA'],key=lambda o:o.name):
  s.camera=cam;s.render.filepath=str(out/'Fotos_Transparentes'/f'{s.name}_{cam.name.split(".")[0]}.png');bpy.ops.render.render(write_still=True)
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and 'Isometrica' in o.name)
bpy.context.window.scene=bpy.data.scenes['01_Conjunto_montado'];bpy.ops.wm.save_as_mainfile(filepath=str(out/'Montajes_Presentacion.blend'))
print('24 PNG RGBA LISTOS')
