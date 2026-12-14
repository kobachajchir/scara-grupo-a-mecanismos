import bpy,math,json
from pathlib import Path
from mathutils import Matrix,Vector
out=Path(bpy.data.filepath).parent;j=json.loads((out/'geometria.json').read_text());sc=bpy.data.scenes['01_Conjunto_montado'];bpy.context.window.scene=sc
path=next(p for p in j['meshes'] if Path(p).name=='Carcasa.ipt');me=bpy.data.meshes.get('Carcasa');ob=bpy.data.objects.new('Carcasa_planetario',me.copy());sc.collection.objects.link(ob);ob.rotation_euler.x=math.pi;ob.location.z=.318;ob.data.materials.clear();ob.data.materials.append(bpy.data.materials['Aluminio mecanizado']);ob['Archivo_CAD']=path
sc.objects['Eje_salida_montado'].location.z=.353
# Improve material readability in the presentation lighting.
for mat in bpy.data.materials:
 if mat.use_nodes:
  p=mat.node_tree.nodes.get('Principled BSDF')
  if p and mat.name in ['Acero pulido','Aluminio mecanizado']:
   p.inputs['Metallic'].default_value=.4;p.inputs['Roughness'].default_value=.32
for s in bpy.data.scenes:
 if s.name[:2] in ['01','02','03','04']:
  s.view_settings.exposure=-1.3;s.render.engine='BLENDER_EEVEE_NEXT';s.eevee.shadow_pool_size='16';s.eevee.taa_render_samples=48;s.eevee.use_shadows=True
# Reframe assembly after adding the full housing.
center=Vector((0,0,.1765));size=.42
for cam in [o for o in sc.objects if o.type=='CAMERA']:
 direction=(cam.location-Vector((0,0,.1465))).normalized();cam.location=center+direction*1.2;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=.54
sc.camera=next(o for o in sc.objects if o.type=='CAMERA' and 'Isometrica' in o.name)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Montajes_Presentacion.blend'))
for s in [sc,bpy.data.scenes['02_Gripper_sujetando']]:
 bpy.context.window.scene=s;s.camera=next(o for o in s.objects if o.type=='CAMERA' and 'Isometrica' in o.name);s.render.resolution_x=1400;s.render.resolution_y=1400;s.render.filepath=str(out/'Fotos'/f'{s.name}_Isometrica.png');bpy.ops.render.render(write_still=True)
print('ACTUALIZADO')
