"""Cortes A-A del gripper 1M (cerrado/abierto, completo y zoom de conos) desde Montajes_Presentacion.blend. No modifica el .blend.
Uso: blender -b --factory-startup -P render_corte_gripper.py"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
ROOT = r"D:\ProyectoMecanismos\Trabajo Practico Integrador"
OUT = os.path.join(ROOT, "Informe_Unificado", "figuras")
bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, "Presentacion_Blender", "Montajes_Presentacion.blend"))
COL = {'bloqueo': (.95, .45, .05), 'desbloqueo': (.95, .78, .10), 'lengueta': (.80, .06, .08), 'dedo': (.10, .35, .75), 'zapata': (.45, .10, .60),
       'tirante': (.22, .22, .25), 'resorte': (.10, .55, .25), 'arandela': (.05, .45, .50), 'guia_resorte': (.55, .60, .62), 'soporte': (.72, .76, .80),
       'tapa': (.72, .76, .80), 'festo_cuerpo': (.35, .45, .55), 'festo_vastago': (.55, .58, .62), 'acople': (.50, .52, .56), 'tope': (.80, .80, .55), 'carga': (.70, .40, .25)}


def color(n):
    n = n.lower()
    for k in ('desbloqueo', 'bloqueo', 'lengueta_acero', 'dedo', 'zapata_acero', 'tirante', 'arandela_movil', 'guia_resorte', 'soporte', 'tapa', 'festo_cuerpo', 'festo_vastago', 'acople', 'tope', 'carga'):
        if k in n and not n.startswith(('t_', 'w_', 'n_')):
            return COL[{'lengueta_acero': 'lengueta', 'zapata_acero': 'zapata', 'arandela_movil': 'arandela'}.get(k, k)]
    return (.45, .47, .50)


def mat(c, f=1.0):
    m = bpy.data.materials.new('m')
    m.use_nodes = True
    p = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (*[x * f for x in c], 1)
    p.inputs['Roughness'].default_value = .6
    p.inputs['Metallic'].default_value = 0
    return m


def estado(escena, sufijo, z_ar):
    src = bpy.data.scenes[escena]
    bpy.context.window.scene = src
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    data = []
    for o in src.objects:
        if o.type != 'MESH' or 'Suelo' in o.name or o.hide_render or 'Resorte' in o.name:
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        data.append((o.name, bm))
    # la carga de la escena abierta se oculta; en la cerrada fija el cero
    zs = [v.co.z for n, b in data if 'Tirante' in n for v in b.verts]
    z0 = min(zs)
    off = z_ar[0] - z0 * 1000     # mm: el tirante arranca en -28.69 (cerrado) / -22.69 (abierto)
    # resorte representativo (envolvente 1L51090: De 50, Di 25)
    za, zb = z_ar[1], 55.0
    bm = bmesh.new()
    n, seg, coils = 420, 12, 6.0
    rings = []
    for i in range(n + 1):
        t = i / n
        a = 2 * math.pi * coils * t
        z = za + 5 + (zb - za - 10) * t
        c = Vector((18.75 * math.cos(a), 18.75 * math.sin(a), z))
        e = Vector((math.cos(a), math.sin(a), 0))
        ring = []
        for (x, y) in ((-5.75, -3.2), (5.75, -3.2), (5.75, 3.2), (-5.75, 3.2)):
            p = c + e * x + Vector((0, 0, y))
            ring.append(bm.verts.new((p - Vector((0, 0, off))) / 1000))
        rings.append(ring)
    for r, s in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((r[k], r[(k + 1) % 4], s[(k + 1) % 4], s[k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    data.append(('Resorte_rep', bm))
    sc = bpy.data.scenes.new('corte_' + sufijo)
    for n, bm in data:
        bmesh.ops.transform(bm, matrix=Matrix.Translation((0, 0, off / 1000)), verts=bm.verts)
        bmesh.ops.scale(bm, vec=(1000, 1000, 1000), verts=bm.verts)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0.137, 0), plane_no=(0, -1, 0), clear_outer=True)
        cut = [g for g in r['geom_cut'] if isinstance(g, bmesh.types.BMEdge)]
        if not bm.faces and not cut:
            continue
        for f in bm.faces:
            f.material_index = 0
        if cut:
            fr = bmesh.ops.triangle_fill(bm, edges=cut, use_beauty=True, use_dissolve=False)
            for g in fr['geom']:
                if isinstance(g, bmesh.types.BMFace):
                    g.material_index = 1
        me = bpy.data.meshes.new(n)
        bm.to_mesh(me)
        bm.free()
        c = COL['resorte'] if n == 'Resorte_rep' else color(n)
        me.materials.append(mat([min(1, .45 * x + .45) for x in c]))
        me.materials.append(mat(c))
        sc.collection.objects.link(bpy.data.objects.new(n, me))
    bpy.context.window.scene = sc
    w = bpy.data.worlds.new('w')
    w.use_nodes = True
    bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND')
    bg.inputs[0].default_value = (1, 1, 1, 1)
    bg.inputs[1].default_value = .75
    sc.world = w
    ld = bpy.data.lights.new('s', 'SUN')
    ld.energy = 1.6
    lo = bpy.data.objects.new('s', ld)
    lo.rotation_euler = (math.radians(55), math.radians(-18), 0)
    sc.collection.objects.link(lo)
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 24
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.cameras.new('c')
    cam.type = 'ORTHO'
    cam.clip_end = 5000
    co = bpy.data.objects.new('c', cam)
    co.rotation_euler = (math.radians(90), 0, 0)
    sc.collection.objects.link(co)
    sc.camera = co
    # (nombre, xc, zc, ancho mm, alto mm, px ancho)
    for nm, xc, zc, an, al, px in (('completo', 0, 85, 190, 330, 1100), ('zoom', 0, 70, 96, 84, 2000), ('zoomres', 0, 14, 110, 100, 1800)):
        sc.render.resolution_x = px
        sc.render.resolution_y = round(px * al / an)
        sc.render.resolution_percentage = 100
        cam.ortho_scale = max(an, al)
        co.location = (xc, -1500, zc)
        sc.render.filepath = os.path.join(OUT, f'corte_{sufijo}_{nm}.png')
        bpy.ops.render.render(write_still=True, scene=sc.name)
        print('OK', sc.render.filepath)


estado('02_Gripper_sujetando', 'cerrado', (-28.69, -22.69))
estado('03_Gripper_abierto', 'abierto', (-22.69, -16.69))
