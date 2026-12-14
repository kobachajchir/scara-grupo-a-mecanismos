"""Escenas Blender y vistas PNG a partir de la geometría de FreeCAD."""
from pathlib import Path
import json
import sys
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
CAD = PACK / "02_Modelos_3D"
RENDERS = PACK / "03_Renders"
DATA = json.loads(Path(sys.argv[sys.argv.index("--") + 1]).read_text(encoding="utf-8"))
MM = 0.001

# RGB lineal para un fondo neutro y piezas distinguibles bajo iluminación de estudio.
LOOK = {
    "frame": ((0.021, 0.119, 0.205), 0.70, 0.31),
    "jaw": ((0.155, 0.21, 0.26), 0.80, 0.29),
    "steel": ((0.40, 0.53, 0.64), 0.86, 0.25),
    "cam": ((0.60, 0.31, 0.095), 0.76, 0.27),
    "spring": ((0.63, 0.73, 0.83), 0.88, 0.22),
    "pu": ((0.025, 0.35, 0.23), 0.08, 0.49),
    "dark": ((0.065, 0.09, 0.135), 0.72, 0.33),
    "festo": ((0.49, 0.58, 0.65), 0.70, 0.30),
    "part": ((0.21, 0.27, 0.32), 0.69, 0.36),
    "floor": ((0.059, 0.081, 0.12), 0.10, 0.48),
}

def material(name, values):
    color, metal, rough = values
    result = bpy.data.materials.new(name)
    result.diffuse_color = (*color, 1)
    result.use_nodes = True
    shader = next(n for n in result.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = rough
    return result


def collection(name, parent):
    col = bpy.data.collections.new(name)
    parent.children.link(col)
    return col


def orient(obj, target):
    obj.rotation_euler = (Vector(target) * MM - obj.location).to_track_quat("-Z", "Y").to_euler()


def lamp(stage, name, point, target, watts, size, color):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.shape, data.size, data.color = watts, "DISK", size, color
    obj = bpy.data.objects.new(name, data)
    stage.objects.link(obj)
    obj.location = Vector(point) * MM
    orient(obj, target)


def camera(stage, position, target, size):
    optic = bpy.data.cameras.new("Cámara ortográfica")
    optic.type = "ORTHO"
    optic.ortho_scale = size * MM
    optic.clip_start, optic.clip_end = 0.002, 20
    obj = bpy.data.objects.new("Cámara ortográfica", optic)
    stage.objects.link(obj)
    obj.location = Vector(position) * MM
    orient(obj, target)
    return obj


def model_mesh(key, variant, item, materials, cache):
    token = (key, variant)
    if token in cache:
        return cache[token]
    raw = item[variant]
    mesh = bpy.data.meshes.new(key + " · " + variant)
    mesh.from_pydata([tuple(c*MM for c in v) for v in raw["v"]], [], raw["f"])
    mesh.update()
    mesh.materials.append(materials[item["material"]])
    cache[token] = mesh
    return mesh


def work_scene(name, mode, position, target, size, res, floor, transparent, materials, cache):
    scene = bpy.data.scenes.new(name)
    world = bpy.data.worlds.new("Ambiente · " + name)
    world.use_nodes = True
    background = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    background.inputs["Color"].default_value = (0.16, 0.20, 0.27, 1)
    background.inputs["Strength"].default_value = 0.55
    scene.world = world
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "MILLIMETERS"
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.adaptive_threshold = 0.035
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5
    scene.render.film_transparent = transparent
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    scene.view_settings.view_transform = "AgX"
    if transparent and mode != "section":
        background.inputs["Strength"].default_value = 0.65
    stage = collection("Estudio · cámaras e iluminación", scene.collection)
    parts = collection("Gripper SCARA · R01", scene.collection)
    groups = {key: collection(label, parts) for key, label in DATA["groups"].items()}
    for key, item in DATA["items"].items():
        variant = "closed"
        if mode == "section":
            if item["cut"] is None:
                continue
            variant = "cut"
        if mode in ("open", "bottom"):
            if key == "R01":
                continue
            variant = "open" if item["open"] is not None else "closed"
        mesh = model_mesh(key, variant, item, materials, cache)
        obj = bpy.data.objects.new(key + " · " + item["name"], mesh)
        obj["ID BOM"] = key
        obj["Material de referencia"] = DATA["materials"][item["material"]][0]
        groups[item["group"]].objects.link(obj)
        if mode == "exploded":
            obj.location = Vector(item["explode"]) * MM
    if floor is not None:
        plane = bpy.data.meshes.new("Suelo de estudio")
        plane.from_pydata([(-20,-20,0),(20,-20,0),(20,20,0),(-20,20,0)], [], [(0,1,2,3)])
        plane.materials.append(materials["floor"])
        obj = bpy.data.objects.new("Suelo de estudio", plane)
        stage.objects.link(obj)
        obj.location.z = floor * MM
    scene.camera = camera(stage, position, target, size)
    lamp(stage, "Luz principal", (205,-300,395), (0,0,84), 38, 0.32, (1.0,0.93,0.83))
    lamp(stage, "Relleno suave", (-245,-235,82), (0,0,86), 17, 0.26, (0.78,0.89,1.0))
    lamp(stage, "Contorno", (110,240,320), (0,0,90), 30, 0.21, (0.86,0.95,1.0))
    if mode in ("open", "bottom"):
        lamp(stage, "Relleno bajo mordazas", (45,-160,-170), (0,0,20), 12, 0.23, (1.0,0.97,0.88))
    return scene, parts


def main():
    template = bpy.context.scene
    materials = {key: material(DATA["materials"].get(key, ("Estudio",))[0], value)
                 for key, value in LOOK.items()}
    cache = {}
    plans = [
        ("01 · Agarre cerrado", "closed", (357,-515,208), (0,0,98), 395, (1280,1460), -64.25, False, "01_Ensamble_cerrado"),
        ("02 · Apertura radial", "open", (275,-430,-190), (0,0,95), 385, (1200,1360), None, True, "02_Ensamble_abierto"),
        ("03 · Corte axial A-A", "section", (30,-655,121), (0,0,99), 358, (1160,1370), None, True, "03_Corte_A-A"),
        ("04 · Despiece", "exploded", (390,-740,322), (0,0,111), 550, (1500,1560), None, True, "04_Despiece"),
        ("05 · Alzado ortogonal", "front", (0,-600,99), (0,0,99), 351, (940,1240), None, True, "05_Alzado"),
        ("06 · Planta inferior", "bottom", (0,0,-500), (0,0,0), 211, (1000,1000), None, True, "06_Planta_inferior_abierta"),
    ]
    built = []
    for name, mode, point, target, size, res, floor, clean, slug in plans:
        scene, parts = work_scene(name, mode, point, target, size, res, floor, clean, materials, cache)
        built.append((scene, parts, slug, mode))
    hero, model, _, _ = built[0]
    bpy.context.window.scene = hero
    bpy.data.scenes.remove(template)
    for obj in model.all_objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(CAD / "Gripper_SCARA_R01_Cerrado.glb"), export_format="GLB",
        use_selection=True, export_yup=True, export_cameras=False, export_lights=False
    )
    for obj in model.all_objects:
        obj.select_set(False)
    for scene, _, slug, _ in built:
        scene.render.filepath = "//../03_Renders/" + slug + ".png"
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                space = area.spaces.active
                space.region_3d.view_rotation = hero.camera.rotation_euler.to_quaternion()
                space.region_3d.view_location = Vector((0, 0, 0.097))
                space.region_3d.view_distance = 0.53
                space.region_3d.view_perspective = "ORTHO"
                space.overlay.show_floor = False
                space.overlay.show_axis_x = False
                space.overlay.show_axis_y = False
                space.overlay.show_extras = False
                space.shading.type = "SOLID"
                space.shading.color_type = "MATERIAL"
    bpy.ops.wm.save_as_mainfile(filepath=str(CAD / "Gripper_SCARA_R01.blend"))
    for scene, _, slug, mode in built:
        print(f"Renderizando {slug}", flush=True)
        bpy.context.window.scene = scene
        scene.render.filepath = str(RENDERS / (slug + ".png"))
        if mode in ("front", "bottom"):
            scene.cycles.samples = 14
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()

