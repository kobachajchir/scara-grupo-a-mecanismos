import bpy,bmesh,json
from pathlib import Path
out=Path(bpy.data.filepath).parent;j=json.loads((out/'geometria.json').read_text());path=next(k for k in j['meshes'] if Path(k).name=='Carcasa.ipt');vs=[];fs=[]
for p in j['meshes'][path]:
 off=len(vs);v=p['v'];f=p['f'];vs.extend([tuple(q*.01 for q in v[k:k+3]) for k in range(0,len(v),3)]);fs.extend([tuple(q-1+off for q in f[k:k+3]) for k in range(0,len(f),3)])
original=bpy.data.meshes.new('Carcasa_original_referencia');original.from_pydata(vs,[],fs);original.update()
def split(above,cutaway=False):
 me=original.copy();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=(0,0,.098),plane_no=(0,0,1),clear_inner=above,clear_outer=not above)
 if cutaway:bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=(0,0,0),plane_no=(0,-1,0),clear_outer=True)
 bm.to_mesh(me);bm.free();me.materials.clear();me.materials.append(bpy.data.materials['Aluminio mecanizado']);return me
for sn in ['01_Conjunto_montado','05_Planetario_en_corte','06_Planetario_despiece']:
 s=bpy.data.scenes[sn]
 for ob in s.objects:
  if ob.name.startswith('Carcasa_planetario'):ob.data=split(False,sn.startswith('05'))
  if ob.name.startswith('Tapa_planetario'):ob.data=split(True,sn.startswith('05'))
 if sn.startswith('06'):
  next(o for o in s.objects if o.name.startswith('Carcasa_planetario')).location.x=.22
 if sn.startswith('01'):continue
 bpy.context.window.scene=s
 for cam in [o for o in s.objects if o.type=='CAMERA']:
  s.camera=cam;s.render.filepath=str(out/'Fotos_Transparentes'/f'{s.name}_{cam.name.split(".")[0]}.png');bpy.ops.render.render(write_still=True)
 s.camera=next(o for o in s.objects if o.type=='CAMERA' and 'Isometrica' in o.name)
bpy.context.window.scene=bpy.data.scenes['01_Conjunto_montado'];bpy.ops.wm.save_as_mainfile(filepath=str(out/'Montajes_Presentacion.blend'));print('DESPIECE VISIBLE')
