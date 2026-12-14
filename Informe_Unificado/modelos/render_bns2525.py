"""Vista ilustrativa del THK BNS 2525, reconstruido con las cotas del catalogo 515-1E (A15-306/307). Ranuras simplificadas.
Uso: blender -b --factory-startup -P render_bns2525.py"""
import bpy, math, os
import numpy as np
from mathutils import Vector
OUT = r"D:\ProyectoMecanismos\Trabajo Practico Integrador\Informe_Unificado\figuras"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def mat(n, c, m=.6, r=.35):
    x = bpy.data.materials.new(n)
    x.use_nodes = True
    p = next(k for k in x.node_tree.nodes if k.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (*c, 1)
    p.inputs['Metallic'].default_value = m
    p.inputs['Roughness'].default_value = r
    return x


ACERO, VERDE, AZUL, OSC = mat('acero', (.60, .62, .65), .85, .28), mat('husillo', (.08, .38, .18), .2, .4), mat('estriado', (.06, .20, .50), .2, .4), mat('osc', (.10, .11, .12), .4, .45)


def obj(n, v, f, m, smooth=True):
    me = bpy.data.meshes.new(n)
    me.from_pydata(v, [], f)
    me.update()
    o = bpy.data.objects.new(n, me)
    sc.collection.objects.link(o)
    me.materials.append(m)
    if smooth:
        me.shade_smooth()
    return o


def perfil(n, rz, m, seg=128):
    """Solido de revolucion de un perfil cerrado (r, z)."""
    v, f, k = [], [], len(rz)
    for s in range(seg):
        a = 2 * math.pi * s / seg
        v += [(r * math.cos(a), r * math.sin(a), z) for r, z in rz]
    for s in range(seg):
        for j in range(k):
            f.append((s * k + j, ((s + 1) % seg) * k + j, ((s + 1) % seg) * k + (j + 1) % k, s * k + (j + 1) % k))
    return obj(n, v, f, m, False)


def agujeros(o, rp, d, n, z0, z1, fase=0):
    for i in range(n):
        a = 2 * math.pi * i / n + fase
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=d / 2, depth=z1 - z0 + 4, location=(rp * math.cos(a), rp * math.sin(a), (z0 + z1) / 2))
        c = bpy.context.object
        md = o.modifiers.new('b', 'BOOLEAN')
        md.object, md.operation, md.solver = c, 'DIFFERENCE', 'EXACT'
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier='b')
        bpy.data.objects.remove(c, do_unlink=True)


# eje: d=25, dc=21.9, db=18, avance 25; ranura helicoidal (2 entradas) y 2 x 2 ranuras rectas superpuestas
L, NZ, NT = 350, 1100, 220
th = np.linspace(0, 2 * np.pi, NT, endpoint=False)
zz = np.linspace(0, L, NZ)
TT, ZZ = np.meshgrid(th, zz)
dif = lambda a: np.abs((a + np.pi) % (2 * np.pi) - np.pi)
R = np.full_like(TT, 12.5)
for k in range(2):
    R -= 1.45 * np.clip(1 - (dif(TT - 2 * np.pi * ZZ / 25 - k * np.pi) * 12.5 / 2.3) ** 2, 0, None) ** .5 * 1.0
for k in range(4):
    R = np.minimum(R, 12.5 - 1.2 * np.clip(1 - (dif(TT - k * np.pi / 2 - .3) * 12.5 / 1.5) ** 2, 0, None) ** .5)
R = np.maximum(R, 10.95)
R = np.where((ZZ < 18), 10.0, R)
v = np.stack([R * np.cos(TT), R * np.sin(TT), ZZ], -1).reshape(-1, 3).tolist()
f = [(i * NT + j, i * NT + (j + 1) % NT, (i + 1) * NT + (j + 1) % NT, (i + 1) * NT + j) for i in range(NZ - 1) for j in range(NT)]
n0 = len(v)
for z in (0, L):
    v += [(9 * math.cos(a), 9 * math.sin(a), z) for a in th]
f += [(j, n0 + j, n0 + (j + 1) % NT, (j + 1) % NT) for j in range(NT)]
t0 = (NZ - 1) * NT
f += [(t0 + j, t0 + (j + 1) % NT, n0 + NT + (j + 1) % NT, n0 + NT + j) for j in range(NT)]
f += [(n0 + j, n0 + NT + j, n0 + NT + (j + 1) % NT, n0 + (j + 1) % NT) for j in range(NT)]
eje = obj('eje', v, f, ACERO)
# tuerca husillo: D=72, D1=92, D3=58, L1=65, H=8, B4=43, B5=12.5 ; z de 215 a 280
z = 215
t1 = perfil('tuerca_husillo', [(12.8, z), (29, z), (29, z + 9.5), (36, z + 9.5), (36, z + 44.5), (46, z + 44.5), (46, z + 52.5), (29, z + 52.5), (29, z + 65), (12.8, z + 65)], VERDE)
agujeros(t1, 40.5, 5.5, 6, z + 44.5, z + 52.5)
# tuerca estriada: D7=62, D5=78, D6=53, L2=71, H1=6, B6=55, B7=13 ; z de 60 a 131
z = 60
t2 = perfil('tuerca_estriada', [(12.8, z), (26.5, z), (26.5, z + 13), (39, z + 13), (39, z + 19), (31, z + 19), (31, z + 68), (26.5, z + 68), (26.5, z + 71), (12.8, z + 71)], AZUL)
agujeros(t2, 35, 4.5, 6, z + 13, z + 19)
for o in (t1, t2):
    md = o.modifiers.new('bv', 'BEVEL')
    md.width, md.segments, md.limit_method = .6, 2, 'ANGLE'
w = bpy.data.worlds.new('w')
sc.world = w
w.use_nodes = True
bg = next(k for k in w.node_tree.nodes if k.type == 'BACKGROUND')
bg.inputs[0].default_value = (1, 1, 1, 1)
bg.inputs[1].default_value = .8
for e, rot in ((2.6, (50, 10, 30)), (1.2, (70, 0, -120))):
    l = bpy.data.lights.new('s', 'SUN')
    l.energy = e
    l.angle = .3
    lo = bpy.data.objects.new('s', l)
    lo.rotation_euler = [math.radians(a) for a in rot]
    sc.collection.objects.link(lo)
sc.render.engine = 'CYCLES'
sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'
cam = bpy.data.cameras.new('c')
cam.type = 'ORTHO'
cam.clip_end = 5000
co = bpy.data.objects.new('c', cam)
sc.collection.objects.link(co)
sc.camera = co


def foto(n, d, obj_, esc, wh):
    d = Vector(d).normalized()
    co.location = Vector(obj_) + d * 1500
    co.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    cam.ortho_scale = esc
    sc.render.resolution_x, sc.render.resolution_y = wh
    sc.render.filepath = os.path.join(OUT, n)
    bpy.ops.render.render(write_still=True)
    print('OK', n)


foto('bns_frente.png', (0, -1, 0), (0, 0, 175), 370, (560, 2000))
foto('bns_iso.png', (1, -1.6, .75), (0, 0, 172), 385, (900, 2000))
