import bpy,json,math
from pathlib import Path
from mathutils import Matrix,Vector
ROOT=Path(r'C:\Users\kobac\OneDrive\Escritorio\Facultad\Mecanismos y elementos de maquinas\Trabajo Practico Integrador-20261110T200320Z-1-001\Trabajo Practico Integrador')
OUT=ROOT/'Presentacion_Blender';J=json.loads((OUT/'geometria.json').read_text());I=json.loads((OUT/'inspeccion.json').read_text());O=json.loads((OUT/'ocurrencias.json').read_text())
# Work in a new scene: preserve the user's unsaved default scene.
scene=bpy.data.scenes.new('01_Conjunto_montado');bpy.context.window.scene=scene
mats={}
def mat(n,c,metal=.7,rough=.28):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;mats[n]=m;return m
mat('Pilar | azul industrial',(.035,.15,.24));mat('Aluminio mecanizado',(.58,.64,.7));mat('Acero pulido',(.31,.36,.4));mat('Acero oscuro',(.075,.09,.11));mat('Carga | cobre',(.55,.21,.065));mat('Neumatica',(.025,.035,.045),.1);mat('Fondo',(.07,.085,.11),.05,.7)
cache={}
for path,parts in J['meshes'].items():
 vs=[];fs=[]
 for p in parts:
  off=len(vs);v=p['v'];f=p['f'];vs.extend([tuple(q*.01 for q in v[i:i+3]) for i in range(0,len(v),3)]);fs.extend([tuple(q-1+off for q in f[i:i+3]) for i in range(0,len(f),3)])
 me=bpy.data.meshes.new(Path(path).stem);me.from_pydata(vs,[],fs);me.update();cache[path]=me

def trans(m):
 a=Matrix(m);a.translation*=.01;return a

def material(n):
 n=n.lower()
 if 'carga' in n:return mats['Carga | cobre']
 if any(k in n for k in ['manguera','festo_cuerpo','racor']):return mats['Neumatica']
 if any(k in n for k in ['tubo','caja_reductora','base_fundacion']):return mats['Pilar | azul industrial']
 if n.startswith(('t_','n_','w_')) or any(k in n for k in ['tuerca','tirante','resorte']):return mats['Acero oscuro']
 if any(k in n for k in ['eje','zapata','cono','lengueta']):return mats['Acero pulido']
 return mats['Aluminio mecanizado']

def add(n,path,m=Matrix.Identity(4),sc=None):
 ob=bpy.data.objects.new(n,cache[path]);(sc or scene).collection.objects.link(ob);ob.matrix_world=m;ob.data=ob.data.copy();ob.data.materials.clear();ob.data.materials.append(material(n));ob['Archivo_CAD']=path
 return ob

def walk(rows,base=Matrix.Identity(4),sc=None):
 result=[]
 for r in rows:
  m=base@trans(r.get('matrix',Matrix.Identity(4)))
  if 'mesh' in r:result.append(add(r['name'],r['mesh'],m,sc))
  if 'children' in r:result+=walk(r['children'],m,sc)
 return result

def byfile(n):return next(k for k in cache if Path(k).name==n)
# Preserve the existing base, welded pillar, flange and housing placements.
rr=[r for r in O['Robot_GrupoA.iam'] if 'path' in r];case=next(r for r in rr if 'Caja_Reductora' in r['name']);normal=trans(case['matrix']).inverted()
obs=[]
for r in rr:
 m=normal@trans(r['matrix']);n=Path(r['path']).name
 if n=='Tubo_Bridas_Soldado.iam':
  for sub in I[n]['occ']:
   if Path(sub['path']).suffix=='.ipt':obs.append(add(sub['name'],sub['path'],m@trans(sub['matrix'])))
 else:obs.append(add(r['name'],r['path'],m))
bpy.context.view_layer.update()
zmin=min((ob.matrix_world@Vector(v)).z for ob in obs for v in ob.bound_box)
for ob in obs:ob.location.z-=zmin
# Output shaft: real Eje3, coaxial to the housing. Shaft points downward into the bore.
rot=Matrix.Rotation(math.pi/2,4,'Y');rot.translation=Vector((0,0,-zmin+.09))
shaft=add('Eje_salida_montado',byfile('Eje3.ipt'),rot);obs.append(shaft)
scene['Alcance']='Montaje visual con piezas CAD originales. Sin brazos ni eslabones. Eje de salida posicionado coaxialmente para presentación; no es una comprobación de ajustes.'

# Three grip states from the actual latest reinforced assembly.
gsc=[]
for ix,name in enumerate(['02_Gripper_sujetando','03_Gripper_abierto','04_Gripper_por_agarrar']):
 sc=bpy.data.scenes.new(name);objects=walk(J['scenes']['gripper']['children'],sc=sc)
 for ob in objects:
  if ix>0:
   n=ob.name.split('.')[0];delta=.006*math.tan(math.radians(12))
   if any(k in n for k in ['Dedo_','Zapata_','Lengueta_','T_Lengueta','T_Zapata','W_Zapata']):
    side=-1 if ('izquierd' in n or '_-1_' in n) else 1;ob.location.x+=side*delta
   if n in ['Cono_bloqueo','Cono_desbloqueo','Tirante_M8','Tuerca_apoyo_diafragma','Contratuerca_apoyo','Arandela_movil','Acople','Festo_vastago']:ob.location.z+=.006
   if 'Carga_GrupoA' in n:
    if ix==1:ob.hide_render=True;ob.hide_viewport=True
    else:ob.location.z-=.095
 sc['Alcance']='Gripper_1_millon_Refuerzo_Experimental.iam. Estados de presentación. Apertura axial 6 mm; sin simulación dinámica.'
 gsc.append(sc)

# Studio setup and named cameras.
def bounds(sc):
 vv=[o.matrix_world@Vector(v) for o in sc.objects if o.type=='MESH' and not o.hide_render for v in o.bound_box]
 return Vector([min(v[i] for v in vv) for i in range(3)]),Vector([max(v[i] for v in vv) for i in range(3)])
def studio(sc):
 bpy.context.window.scene=sc;bpy.context.view_layer.update();lo,hi=bounds(sc);center=(lo+hi)/2;size=max(hi-lo)
 sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=True;sc.render.resolution_x=1800;sc.render.resolution_y=1800;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
 sc.world=bpy.data.worlds.new(sc.name+'_Studio');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.27,.32,.4,1);sc.world.node_tree.nodes['Background'].inputs[1].default_value=.4
 sc.view_settings.view_transform='AgX'
 bpy.ops.mesh.primitive_plane_add(size=size*200,location=(center.x,center.y,lo.z-.002));floor=bpy.context.object;floor.name='Suelo_estudio';floor.data.materials.append(mats['Fondo'])
 for n,offset,power,s in [('Principal',(-2,-3,4),550,2),('Relleno',(3,-1,2),350,2),('Contorno',(1,3,3),650,1.5)]:
  ld=bpy.data.lights.new(n,'AREA');ld.energy=power*(size/.4)**2;ld.shape='DISK';ld.size=size*s;ob=bpy.data.objects.new(n,ld);sc.collection.objects.link(ob);ob.location=center+Vector(offset)*size;ob.rotation_euler=(center-ob.location).to_track_quat('-Z','Y').to_euler()
 cams=[]
 for n,direction in [('Isometrica',(1.5,-2,1.25)),('Posterior',(-1.5,2,1.1)),('Frontal',(0,-3,.35)),('Superior',(1,-1,3))]:
  cd=bpy.data.cameras.new(n);cd.type='ORTHO';cd.ortho_scale=size*1.35;cd.lens=55;ob=bpy.data.objects.new('Camara_'+n,cd);sc.collection.objects.link(ob);ob.location=center+Vector(direction)*size;ob.rotation_euler=(center-ob.location).to_track_quat('-Z','Y').to_euler();cams.append(ob)
 sc.camera=cams[0]
 return cams
for sc in [scene]+gsc:studio(sc)
bpy.context.window.scene=scene
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Montajes_Presentacion.blend'))
print('GUARDADO',str(OUT/'Montajes_Presentacion.blend'))
