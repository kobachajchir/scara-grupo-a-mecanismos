import bpy
from pathlib import Path
out=Path(bpy.data.filepath).parent
for sc in bpy.data.scenes:
 if sc.name[:2] not in ['01','02','03','04']:continue
 bpy.context.window.scene=sc
 for cam in sorted([o for o in sc.objects if o.type=='CAMERA'],key=lambda x:x.name):
  if sc.name[:2] in ['03','04'] and not any(k in cam.name for k in ['Isometrica','Frontal']):continue
  sc.camera=cam;sc.render.filepath=str(out/'Fotos'/f'{sc.name}_{cam.name}.png');sc.render.resolution_x=1400;sc.render.resolution_y=1400;sc.render.engine='BLENDER_EEVEE_NEXT';sc.eevee.taa_render_samples=32
  bpy.ops.render.render(write_still=True)
  print('FOTO',sc.render.filepath,flush=True)
