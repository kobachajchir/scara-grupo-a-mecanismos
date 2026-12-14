import bpy
from pathlib import Path
sc=bpy.data.scenes['01_Conjunto_montado'];bpy.context.window.scene=sc
sc.render.engine='BLENDER_EEVEE_NEXT';sc.eevee.taa_render_samples=32;sc.eevee.shadow_pool_size='16';sc.eevee.use_shadows=True
sc.render.resolution_x=1200;sc.render.resolution_y=1200;sc.camera=next(o for o in sc.objects if o.type=='CAMERA' and 'Isometrica' in o.name);sc.render.filepath=str(Path(bpy.data.filepath).parent/'Fotos/01_Conjunto_Isometrica.png');bpy.ops.render.render(write_still=True);print('LISTO')
