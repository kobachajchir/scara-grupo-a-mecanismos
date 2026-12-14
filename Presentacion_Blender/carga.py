import bpy
for s in bpy.data.scenes:
 if s.name[:2] in ['02','03','04']:
  bpy.context.window.scene=s;bpy.context.view_layer.update()
  print(s.name,[(o.name,o.location[:],o.hide_render,o.hide_viewport) for o in s.objects if 'Carga' in o.name or 'Suelo' in o.name])
