import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Matrix,Vector
out=Path(bpy.data.filepath).parent;j=json.loads((out/'geometria.json').read_text());sc=bpy.data.scenes['01_Conjunto_montado'];bpy.context.window.scene=sc
# Reuse the original CAD tessellations; do not create substitute gear shapes.
cache={}
def getmesh(path):
 if path in cache:return cache[path]
 vs=[];fs=[]
 for p in j['meshes'][path]:
  off=len(vs);v=p['v'];f=p['f'];vs.extend([tuple(q*.01 for q in v[k:k+3]) for k in range(0,len(v),3)]);fs.extend([tuple(q-1+off for q in f[k:k+3]) for k in range(0,len(f),3)])
 me=bpy.data.meshes.new(Path(path).stem+'_CAD');me.from_pydata(vs,[],fs);me.update();cache[path]=me;return me

def trans(m):
 a=Matrix(m);a.translation*=.01;return a

def flatten(rows,m=Matrix.Identity(4)):
 result=[]
 for r in rows:
  a=m@trans(r['matrix'])
  if 'children' in r:result+=flatten(r['children'],a)
  else:result.append((r,a))
 return result

def material(name,color,metal=.6):
 mat=bpy.data.materials.get(name) or bpy.data.materials.new(name);mat.diffuse_color=(*color,1);mat.use_nodes=True;p=mat.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=.3;return mat
steel=bpy.data.materials['Acero pulido'];carrier_mat=material('Portaplanetarios | azul',(.04,.18,.29));gear_mat=material('Engranajes | acero dorado',(.39,.25,.09));ring_mat=material('Corona | acero',(.2,.24,.29));lid_mat=bpy.data.materials['Aluminio mecanizado']
# Native gear axis X becomes global Z. All gear-to-gear positions are preserved.
base=Matrix(((0,1,0,-.034124227110065544),(0,0,1,.04195050708684603),(1,0,0,.262-.2586114688170493),(0,0,0,1)))
parts=[];planet=0;pin=0
for r,m in flatten(j['scenes']['Caja_Planetaria.iam']['children']):
 filename=Path(r['mesh']).name
 # The generator stores a duplicate mating planet in the sun/planet pair.
 if filename in ['Engranaje recto22.ipt','Brida_Brazo.ipt','Eje3.ipt']:continue
 if filename=='Engranaje recto12.ipt':name='Solar';mat=gear_mat
 elif filename=='Engranaje recto23.ipt':name='Corona_interior';mat=ring_mat
 elif filename=='Engranaje recto11.ipt':planet+=1;name=f'Planeta_{planet}';mat=gear_mat
 elif filename=='Eje2.ipt':pin+=1;name=f'Eje_planeta_{pin}';mat=steel
 elif filename=='Porta_Planetarios.ipt':name='Porta_planetarios';mat=carrier_mat
 elif filename=='Eje1.ipt':name='Eje_solar';mat=steel
 else:continue
 ob=bpy.data.objects.new(name,getmesh(r['mesh']).copy());sc.collection.objects.link(ob);ob.matrix_world=base@m;ob.data.materials.clear();ob.data.materials.append(mat);ob['Archivo_CAD']=r['mesh'];ob['Grupo']='Planetario';parts.append(ob)
assert planet==3 and pin==3
# Orient the original housing upright: its upper solid section is the lid.
housing=sc.objects['Carcasa_planetario'];housing.rotation_euler=(0,0,0);housing.location=(0,0,.220)
original_mesh=housing.data.copy()
def slice_mesh(me,z,keep_above):
 new=me.copy();bm=bmesh.new();bm.from_mesh(new)
 bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=(0,0,z),plane_no=(0,0,1),clear_inner=keep_above,clear_outer=not keep_above)
 edges=[e for e in bm.edges if e.is_boundary and all(abs(v.co.z-z)<1e-6 for v in e.verts)]
 if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(new);bm.free();new.update();return new
housing.data=slice_mesh(original_mesh,.100,False);housing['Grupo']='Planetario';housing['Archivo_CAD']=next(k for k in j['meshes'] if Path(k).name=='Carcasa.ipt')
lid=bpy.data.objects.new('Tapa_planetario',slice_mesh(original_mesh,.100,True));sc.collection.objects.link(lid);lid.location=(0,0,.220);lid.data.materials.clear();lid.data.materials.append(lid_mat);lid['Archivo_CAD']=housing['Archivo_CAD'];lid['Grupo']='Planetario';lid['Nota']='Sección superior original de Carcasa.ipt, separada para visualizar la tapa.'
shaft=sc.objects['Eje_salida_montado'];shaft.rotation_euler=(0,-math.pi/2,0);shaft.location=(0,0,.249);shaft['Grupo']='Planetario'
# Output mounting flange, already present in the CAD assembly.
path=next(k for k in j['meshes'] if Path(k).name=='Brida_Brazo.ipt');flange=bpy.data.objects.new('Brida_salida',getmesh(path).copy());sc.collection.objects.link(flange);flange.data.materials.clear();flange.data.materials.append(lid_mat);flange.location=(0,0,.345);flange['Archivo_CAD']=path;flange['Grupo']='Planetario'
sc['Alcance']='Conjunto con solar, corona, tres planetas y ejes, portaplanetarios, ejes solar/salida y carcasa con tapa. Geometría CAD real. Montaje visual sin verificación mecánica de ajustes.'
bpy.context.view_layer.update()
# Keep all scenes independently editable, including lighting and cameras.
def duplicate_scene(source,name):
 ns=bpy.data.scenes.new(name);ns.world=source.world;ns.render.engine='BLENDER_EEVEE_NEXT';ns.eevee.shadow_pool_size='16';ns.eevee.taa_render_samples=64;ns.eevee.use_shadows=True;ns.render.resolution_x=1400;ns.render.resolution_y=1400;ns.render.resolution_percentage=100;ns.view_settings.view_transform='AgX';ns.view_settings.exposure=source.view_settings.exposure
 mapping={}
 for ob in source.objects:
  cp=ob.copy()
  if ob.data:cp.data=ob.data.copy()
  ns.collection.objects.link(cp);mapping[ob.name]=cp
 ns.camera=mapping[source.camera.name]
 return ns,mapping
cut,cm=duplicate_scene(sc,'05_Planetario_en_corte')
# Reveal the internal gear train through a CAD-derived half-housing.
for key in ['Carcasa_planetario','Tapa_planetario']:
 ob=cm[key];bm=bmesh.new();bm.from_mesh(ob.data)
 bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=(0,0,0),plane_no=(0,-1,0),clear_outer=True,clear_inner=False)
 edges=[e for e in bm.edges if e.is_boundary and all(abs(v.co.y)<1e-6 for v in e.verts)]
 if edges:bmesh.ops.holes_fill(bm,edges=edges,sides=0)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
# Half the crown and sun shaft to make the sun/planet engagement readable.
ob=cm['Corona_interior'];bm=bmesh.new();bm.from_mesh(ob.data);inv=ob.matrix_world.inverted();co=inv@Vector((0,0,.27));normal=(ob.matrix_world.to_3x3().transposed()@Vector((0,-1,0))).normalized()
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=co,plane_no=normal,clear_outer=True);bm.to_mesh(ob.data);bm.free()
cut['Alcance']='Corte de presentación sobre las mallas CAD. Se retira media carcasa, media tapa y media corona para ver el engrane.'
# Exploded display isolates every component, including the lid.
exp,em=duplicate_scene(sc,'06_Planetario_despiece')
for name,ob in em.items():
 if name=='Carcasa_planetario':ob.location.z+=.10
 elif name=='Tapa_planetario':ob.location.z+=.25
 elif name=='Brida_salida':ob.location.z+=.29
 elif name=='Eje_salida_montado':ob.location.z+=.17
 elif name=='Corona_interior':ob.location.z+=.05
 elif name=='Solar':ob.location.z+=.05
 elif name.startswith('Planeta_'):ob.location.z+=.05
 elif name.startswith('Eje_planeta_'):ob.location.z+=.05
 elif name=='Porta_planetarios':ob.location.z+=.02
 elif name=='Eje_solar':ob.location.z+=.01
exp['Alcance']='Despiece ilustrativo, con separación axial añadida solamente para presentación.'
# Close-up cameras and an overall assembly camera.
def cameras_for(ns,center,scale):
 for cam in [o for o in ns.objects if o.type=='CAMERA']:
  if 'Frontal' in cam.name:d=Vector((0,-3,1.6))
  elif 'Superior' in cam.name:d=Vector((.3,-.8,3))
  elif 'Posterior' in cam.name:d=Vector((-1.4,2,1.5))
  else:d=Vector((1.5,-2.3,2))
  cam.location=Vector(center)+d*.5;cam.rotation_euler=(Vector(center)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale
cameras_for(cut,(0,0,.282),.25);cameras_for(exp,(0,0,.32),.79)
# First inspect one closed and one cutaway render before generating the remaining views.
bpy.context.window.scene=sc;sc.camera=next(o for o in sc.objects if o.type=='CAMERA' and 'Isometrica' in o.name)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Montajes_Presentacion.blend'))
for ns in [sc,cut]:
 bpy.context.window.scene=ns;ns.camera=next(o for o in ns.objects if o.type=='CAMERA' and 'Isometrica' in o.name);ns.render.filepath=str(out/'Fotos'/f'{ns.name}_Camara_Isometrica.png');bpy.ops.render.render(write_still=True)
print('PLANETARIO COMPLETO',len(parts),'piezas internas; tapa separada de geometría original')
