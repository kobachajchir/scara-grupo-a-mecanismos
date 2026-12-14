"""Genera sólidos de FreeCAD, STEP y las mallas de presentación a partir de cotas en mm."""
from pathlib import Path
import csv
import json
from math import cos, sin, radians, pi, tan
import sys

import FreeCAD as App
import Part
import Import

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
CAD = PACK / "02_Modelos_3D"
CALC = PACK / "04_Calculos"
MESH_FILE = Path(sys.argv[1])
P = json.loads((HERE / "parametros.json").read_text(encoding="utf-8-sig"))
M, S, C, PIECE = (P[key] for key in ("mechanism", "spring", "cylinder", "piece"))
Z = App.Vector(0, 0, 1)
TAPER = tan(radians(M["cone_deg"]))
AXIAL = M["usable_stroke_mm"]
RADIAL = AXIAL * TAPER
R = PIECE["diameter_mm"] / 2
HEIGHT = 1000 * PIECE["mass_kg"] / (PIECE["density_kg_m3"] * pi * (R / 1000) ** 2)
BAND = HEIGHT / 3
K = S["shear_mpa"] * S["wire_mm"] ** 4 / (8 * S["mean_diameter_mm"] ** 3 * S["active_turns"])
SPRING_LENGTH = S["free_length_mm"] - S["preload_n"] / K
SPRING_TOP = S["fixed_seat_z_mm"]
SPRING_BOTTOM = SPRING_TOP - SPRING_LENGTH

# Materiales de presentación. Densidades nominales para estimación CAD, en kg/m³.
MATS = {
    "frame": ("Aluminio de diseño", 2700, (0.055, 0.245, 0.33)),
    "jaw": ("Acero SAE 1045 propuesto", 7850, (0.23, 0.28, 0.32)),
    "steel": ("Acero, calidad pendiente", 7850, (0.48, 0.56, 0.62)),
    "cam": ("Acero, acabado de representación", 7850, (0.61, 0.37, 0.13)),
    "spring": ("Acero de resorte ASTM A228 propuesto", 7850, (0.43, 0.54, 0.61)),
    "pu": ("Poliuretano, grado pendiente", 1200, (0.075, 0.61, 0.43)),
    "dark": ("Acero, calidad pendiente", 7850, (0.12, 0.16, 0.20)),
    "festo": ("Envolvente del actuador Festo", 0, (0.60, 0.67, 0.73)),
    "part": ("Pieza de referencia de la Guía 7", 7830, (0.29, 0.35, 0.42)),
}
GROUPS = {
    "Frame": "01 · Estructura fija", "Jaw": "02 · Mordazas y guías",
    "Drive": "03 · Conos, vástago y resorte", "Actuator": "04 · Actuador e interfaz Z",
    "Payload": "05 · Carga de referencia",
}


def v(x=0, y=0, z=0):
    return App.Vector(x, y, z)


def cylinder(radius, bottom, height, x=0, y=0):
    return Part.makeCylinder(radius, height, v(x, y, bottom))


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, v(x0, y0, z0))


def ring(radius, hole, bottom, height):
    return cylinder(radius, bottom, height).cut(cylinder(hole, bottom - 1, height + 2))


def radial_profile(points, degrees=360, center=0):
    vertices = [v(radius, 0, z) for radius, z in points]
    face = Part.Face(Part.makePolygon(vertices + [vertices[0]]))
    result = face.revolve(v(), Z, degrees)
    result.rotate(v(), Z, center - degrees / 2)
    return result


def place(shape, angle=0, radial=0, z=0):
    result = shape.copy()
    result.translate(v(radial, 0, z))
    if angle:
        result.rotate(v(), Z, angle)
    return result


def holes(shape, coordinates, radius, bottom, height):
    for x, y in coordinates:
        shape = shape.cut(cylinder(radius, bottom, height, x, y))
    return shape


def cam_radius(radius, z):
    return radius - (z - M["cone_datum_z_mm"]) * TAPER


def spring(length, bottom):
    wire_radius = S["wire_mm"] / 2
    mean_radius = S["mean_diameter_mm"] / 2
    pitch = (length - S["wire_mm"]) / S["total_turns"]
    helix = Part.makeHelix(pitch, length - S["wire_mm"], mean_radius)
    tangent = v(0, 2 * pi * mean_radius / pitch, 1)
    section = Part.Wire(Part.makeCircle(wire_radius, v(mean_radius, 0, 0), tangent))
    coil = Part.Wire(helix.Edges).makePipeShell([section], True, True)
    coil.translate(v(0, 0, bottom + wire_radius))
    return coil


def pieces(opening):
    stroke = AXIAL if opening else 0
    spread = RADIAL if opening else 0
    items = {}

    def add(key, name, group, material, shape, explode=(0, 0, 0), mass=None):
        items[key] = dict(name=name, group=group, material=material, shape=shape,
                          explode=explode, mass=mass)
    def radial_vector(angle, magnitude, z=0):
        return (magnitude * cos(radians(angle)), magnitude * sin(radians(angle)), z)

    # Marcos anulares y puentes. Las separaciones radiales dejan libre el recorrido.
    add("A01", "Anillo inferior de bastidor", "Frame", "frame", ring(82, 74, 40, 9))
    guide_floor = M["rail_datum_z_mm"]
    jaw_start = guide_floor + 4.4
    jaw_top = jaw_start + M["jaw_thickness_mm"]
    jaw_width = M["jaw_width_mm"] / 2
    mount_xy = [(x, y) for x in (-25, 25) for y in (-25, 25)]
    mount_top = 176 + C["body_length_mm"]
    bolt_xy = [(21*cos(radians(a)), 21*sin(radians(a))) for a in (45, 135, 225, 315)]

    upper_ring = ring(82, 42, mount_top, 8)
    connector = holes(ring(31, 10, mount_top, 8), bolt_xy, 3.4, mount_top-1, 10)
    lower_plate = holes(ring(44, 9, 170, 6), mount_xy, 4.4, 169, 8)
    spring_seat = ring(24.5, 8.15, SPRING_TOP, 7)
    foot = box(48, 85, -17, 17, guide_floor, jaw_start - 0.2)
    walls = box(48, 85, 12.7, 17, jaw_start - 0.25, jaw_top + 0.3)
    walls = walls.fuse(box(48, 85, -17, -12.7, jaw_start - 0.25, jaw_top + 0.3))
    upright_link = box(77, 81, -16, 16, jaw_top, 40.1)
    guide_body = foot.fuse(walls).fuse(upright_link).removeSplitter()
    top_shoe = holes(box(48, 84, -17, 17, jaw_top + 0.17, jaw_top + 3.67),
                     [(x, y) for x in (52, 79) for y in (-15, 15)], 1.6,
                     jaw_top - 1, 7)
    guide_body = holes(guide_body, [(x, y) for x in (52, 79) for y in (-15, 15)],
                       1.25, jaw_top-3.0, 4.0)
    # El anillo superior se vincula al buje Z con tres puentes.
    for index, angle in enumerate((60, 180, 300), start=1):
        post = box(73, 81, -7, 7, 49, mount_top)
        post = post.cut(box(74.6, 79.4, -5.4, 5.4, 51, mount_top-2))
        add(f"A02_{index}", f"Montante aligerado {index}", "Frame", "frame",
            place(post, angle), radial_vector(angle, 13))
        spring_seat = spring_seat.fuse(place(box(22, 74, -4, 4, SPRING_TOP, SPRING_TOP+7), angle))
        lower_plate = lower_plate.fuse(place(box(41, 74, -5.5, 5.5, 170, 176), angle))
        upper_ring = upper_ring.fuse(place(box(29, 44, -5, 5, mount_top, mount_top+8), angle))
    add("A03", "Asiento fijo y guía superior del resorte", "Frame", "frame",
        spring_seat.removeSplitter(), (0, 0, 5))
    add("A04", "Placa inferior del actuador y travesaños", "Actuator", "frame",
        lower_plate.removeSplitter(), (0, 0, 68))
    add("A05", "Brida superior de interfaz Z", "Actuator", "frame",
        upper_ring.fuse(connector).removeSplitter(), (0, 0, 105))

    touch_r = R + M["pu_thickness_mm"]
    covered = M["contact_angle_deg"]
    steel_shoe = radial_profile([(touch_r, -BAND), (touch_r+4, -BAND),
                                (touch_r+4, 0), (touch_r, 0)], covered)
    jaw_arm = box(28, 71, -jaw_width, jaw_width, jaw_start, jaw_top)
    # La mordaza abraza el inserto y apoya sus esfuerzos en la guía inferior.
    jaw_leg = box(59, 69, -jaw_width, jaw_width, -BAND, 109)
    jaw_heel = box(50.7, 60, -9, 9, -BAND, 0)
    upper_bridge = box(31, 66, -8, 8, 99, 109)
    follower_post = box(32, 37, -3.5, 3.5, 108, 127)
    inner = M["follower_inner_mm"]
    outer = M["follower_outer_mm"]
    follower_top, follower_bottom = 139, 126
    follower = radial_profile([(cam_radius(inner, follower_bottom), follower_bottom),
                               (cam_radius(outer, follower_bottom), follower_bottom),
                               (cam_radius(outer, follower_top), follower_top),
                               (cam_radius(inner, follower_top), follower_top)], 20)
    jaw = steel_shoe.fuse(jaw_heel).fuse(jaw_leg).fuse(jaw_arm).fuse(upper_bridge)
    jaw = jaw.fuse(follower_post).fuse(follower).removeSplitter()
    insert = radial_profile([(R, -BAND), (touch_r, -BAND), (touch_r, 0), (R, 0)], covered)
    for index, angle in enumerate((0, 120, 240), start=1):
        add(f"B01_{index}", f"Cuerpo de guía radial {index}", "Jaw", "frame", place(guide_body, angle))
        add(f"B02_{index}", f"Tapa de guía radial {index}", "Jaw", "steel",
            place(top_shoe, angle), radial_vector(angle, 12, 5))
        add(f"B03_{index}", f"Mordaza con seguidor {index}", "Jaw", "jaw",
            place(jaw, angle, spread), radial_vector(angle, 40, -8))
        add(f"B04_{index}", f"Inserto cóncavo de 90 grados {index}", "Jaw", "pu",
            place(insert, angle, spread), radial_vector(angle, 19, -23))
        for bolt_no, (x, y) in enumerate([(x, y) for x in (52, 79) for y in (-15, 15)], start=1):
            bolt = cylinder(1.23, jaw_top - 2.8, 6.47, x, y)
            bolt = bolt.fuse(cylinder(2.25, jaw_top+3.67, 1.6, x, y))
            bolt = bolt.cut(Part.makeCylinder(1.1, 0.9, v(x, y, jaw_top+4.6), Z, 360))
            add(f"B05_{index}_{bolt_no}", f"Tornillo guía {index}.{bolt_no}", "Jaw", "dark",
                place(bolt, angle), radial_vector(angle, 12, 12))

    # Dos conos del mismo signo de pendiente. El exterior empuja hacia el eje
    # al bajar. El interior empuja hacia afuera al subir con el vástago.
    z0, z1 = 119, 149
    outer_shell = radial_profile([(cam_radius(outer, z0), z0), (44.5, z0),
                                  (46, z0+1.5), (46, z1), (cam_radius(outer, z1), z1)])
    inner_cone = radial_profile([(8.1, z0), (cam_radius(inner, z0), z0),
                                  (cam_radius(inner, z1), z1), (8.1, z1)])
    carrier = ring(46, 8.1, 149, 6)
    for angle in (60, 180, 300):
        carrier = holes(carrier, [(28*cos(radians(angle)), 28*sin(radians(angle)))], 7.0, 148, 8)
    rod = cylinder(8, SPRING_BOTTOM - 8, 176 - (SPRING_BOTTOM - 8))
    rod = rod.fuse(cylinder(10, 149.2, 4.6))
    active_seat = ring(23.2, 8.1, SPRING_BOTTOM-4.2, 4.2)
    preload_nut = Part.makeCylinder(12, 7, v(0, 0, SPRING_BOTTOM-11.2), Z, 360)
    preload_nut = preload_nut.cut(cylinder(8.05, SPRING_BOTTOM-12, 9))
    stop = ring(15, 8.2, 161, 9)
    add("C01", "Cono exterior de bloqueo", "Drive", "cam", place(outer_shell, z=stroke), (0, 0, 39))
    add("C02", "Cono interior de desbloqueo", "Drive", "cam", place(inner_cone, z=stroke), (0, 0, 11))
    add("C03", "Portaconos móvil", "Drive", "steel", place(carrier, z=stroke), (0, 0, 59))
    add("C04", "Vástago y acople axial esquemático", "Drive", "steel", place(rod, z=stroke), (31, 0, 14))
    add("C05", "Resorte helicoidal de bloqueo", "Drive", "spring",
        spring(SPRING_LENGTH-stroke, SPRING_BOTTOM+stroke), (-39, -2, -8))
    add("C06", "Asiento móvil de resorte", "Drive", "steel", place(active_seat, z=stroke), (0, 0, -36))
    add("C07", "Ajuste de precarga esquemático", "Drive", "dark", place(preload_nut, z=stroke), (0, 0, -52))
    add("C08", "Tope fijo de apertura", "Drive", "dark", stop, (0, 0, 55))

    width = C["body_width_mm"] / 2
    actuator = box(-width, width, -width, width, 176, mount_top)
    actuator = holes(actuator, mount_xy, 3.4, 175, C["body_length_mm"] + 2)
    actuator = actuator.cut(cylinder(12, 175, 10))
    for x in (-width, width):
        for y in (-17, 17):
            x0, x1 = (x-2.1, x+1) if x > 0 else (x-1, x+2.1)
            actuator = actuator.cut(box(x0, x1, y-1.5, y+1.5, 181, mount_top-5))
    port = Part.makeCylinder(3.5, 6, v(0, -width-1, mount_top-13), v(0, 1, 0))
    actuator = actuator.cut(port)
    mass = (C["mass_base_g"] + C["mass_added_per_10mm_g"]*C["stroke_mm"]/10) / 1000
    add("D01", C["model"] + " · envolvente", "Actuator", "festo", actuator, (0, 0, 84), mass)
    add("R01", "Pieza Ø87,5 mm · referencia", "Payload", "part",
        cylinder(R, -HEIGHT-0.015, HEIGHT), (0, 0, -76), PIECE["mass_kg"])
    return items


def save_cad(name, items, editable=False):
    doc = App.newDocument(name)
    groups = {}
    for key, label in GROUPS.items():
        group = doc.addObject("App::DocumentObjectGroup", key + "Set")
        group.Label = label
        groups[key] = group
    features = []
    for key, item in items.items():
        obj = doc.addObject("Part::Feature", "P_" + key)
        obj.Label = key + " · " + item["name"]
        obj.Shape = item["shape"]
        obj.addProperty("App::PropertyString", "MaterialPropuesto", "Gripper")
        obj.MaterialPropuesto = MATS[item["material"]][0]
        obj.addProperty("App::PropertyString", "RevisionDiseno", "Gripper")
        obj.RevisionDiseno = "R01 conceptual"
        if obj.ViewObject:
            obj.ViewObject.ShapeColor = MATS[item["material"]][2]
        groups[item["group"]].addObject(obj)
        features.append(obj)
    if editable:
        info = doc.addObject("App::FeaturePython", "ParametrizacionDeReferencia")
        info.Label = "Cotas de referencia · regenerador en 06_Fuentes"
        for key, dimension in {
            "DiametroPieza": R*2, "AlturaPieza": HEIGHT, "BandaAgarre": BAND,
            "CarreraAxialUtil": AXIAL, "AperturaRadialIdeal": RADIAL,
            "LongitudResorteCerrado": SPRING_LENGTH,
        }.items():
            info.addProperty("App::PropertyLength", key, "Cotas")
            setattr(info, key, dimension)
        info.addProperty("App::PropertyAngle", "SemianguloConos", "Cotas")
        info.SemianguloConos = M["cone_deg"]
    doc.recompute()
    # La pieza de trabajo se exporta como referencia geométrica independiente.
    Import.export(features, str(CAD / (name + ".step")))
    doc.saveAs(str(CAD / (name + ".FCStd")))
    App.closeDocument(doc.Name)


def mesh(shape):
    vertices, faces = shape.tessellate(0.075)
    return {"v": [list(pt) for pt in vertices], "f": [list(face) for face in faces]}


def item_mass(item):
    if item["mass"] is not None:
        return item["mass"]
    return abs(item["shape"].Volume)*MATS[item["material"]][1]/1e9


def save_bom(items):
    with (CALC / "BOM_gripper_R01.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["ID", "Componente", "Conjunto", "Material o referencia", "Masa kg", "Origen de masa"])
        for key, item in items.items():
            source = "Volumen CAD por densidad nominal"
            if key == "D01":
                source = "Estimación de catálogo Festo"
            if key == "R01":
                source = "Guía 7. Excluida de masa del gripper"
            writer.writerow([key, item["name"], GROUPS[item["group"]], MATS[item["material"]][0],
                             f"{item_mass(item):.5f}".replace(".", ","), source])


def main():
    closed, opened = pieces(False), pieces(True)
    save_cad("Gripper_SCARA_R01_Cerrado", closed, True)
    save_cad("Gripper_SCARA_R01_Abierto", opened, True)
    save_bom(closed)
    clip = box(-130, 130, 0, 130, -100, 330)
    data = {
        "mass_kg": sum(item_mass(it) for it in closed.values() if it["group"] != "Payload"),
        "materials": MATS, "groups": GROUPS, "items": {},
    }
    for key, item in closed.items():
        section = item["shape"].common(clip)
        data["items"][key] = {
            "name": item["name"], "group": item["group"], "material": item["material"],
            "explode": item["explode"], "closed": mesh(item["shape"]),
            "open": mesh(opened[key]["shape"]) if key.startswith(("B03", "B04", "C0")) else None,
            "cut": mesh(section) if section.Faces else None,
        }
    MESH_FILE.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    print(f"CAD y BOM generados. Masa nominal del gripper: {data['mass_kg']:.3f} kg", flush=True)


if __name__ == "__main__":
    main()

