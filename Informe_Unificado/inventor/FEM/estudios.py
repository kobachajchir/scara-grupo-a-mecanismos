"""Elasticidad 3D sobre STEP de Inventor con Gmsh y scikit-fem. N, mm, MPa."""
import argparse
import json
from pathlib import Path

import gmsh
import meshio
import numpy as np
from scipy.sparse.linalg import cg
from skfem import Basis, ElementTetP2, ElementVector, FacetBasis, LinearForm, MeshTet, asm
from skfem.helpers import sym_grad, trace
from skfem.models.elasticity import lame_parameters, linear_elasticity


HERE = Path(__file__).resolve().parent
B = json.loads((HERE.parents[1] / "calculo/resultados.json").read_text(encoding="utf-8"))["base"]
SIZES = {
    "Columna": (3.0, 2.2, 1.6), "Brida_D1": (4.0, 3.0, 2.2),
    "Eslabon1": (16.0, 12.0, 9.0), "Eslabon2": (13.0, 10.0, 7.0),
    "Mordaza": (5.0, 4.0, 3.2), "Lengueta": (2.6, 2.0, 1.5),
    "Arandela": (3.0, 2.3, 1.8), "Tirante": (3.5, 2.7, 2.0),
    "Eje_A1": (5.0, 4.0, 3.0), "Perno_A2": (4.0, 3.0, 2.2),
}


def weld_specimen():
    """Remove the foundation and clear the direct annular contact under the tube."""
    occ = gmsh.model.occ
    volumes = gmsh.model.getEntities(3)
    foundation = [(d, t) for d, t in volumes if gmsh.model.getBoundingBox(d, t)[5] < 15.01]
    flange = [(d, t) for d, t in volumes if abs(gmsh.model.getBoundingBox(d, t)[5] - B["z_cordon"]) < .01]
    occ.remove(foundation, recursive=True)
    z = B["z_cordon"]
    relief = (3, occ.addCylinder(0, 0, z - .2, 0, 0, .4, B["rt_o"]))
    occ.cut(flange, [relief])
    occ.synchronize()
    first, *rest = gmsh.model.getEntities(3)
    occ.fuse([first], rest)
    occ.synchronize()
    if len(gmsh.model.getEntities(3)) != 1:
        raise ValueError("El filete debe ser la única trayectoria resistente en el pie.")


def surface_data():
    faces = []
    for _, tag in gmsh.model.getEntities(2):
        faces.append({
            "tag": tag, "kind": gmsh.model.getType(2, tag),
            "bounds": np.array(gmsh.model.getBoundingBox(2, tag)),
            "center": np.array(gmsh.model.occ.getCenterOfMass(2, tag)),
        })
    return faces


def mesh_geometry(case, h, destination):
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.option.setNumber("General.NumThreads", 4)
        gmsh.option.setString("Geometry.OCCTargetUnit", "MM")
        gmsh.open(str(HERE / "STEP" / (case + ".step")))
        if case == "Columna":
            weld_specimen()
        faces = surface_data()
        outer_size = {"Columna": 22., "Brida_D1": 15.}.get(case, h)
        gmsh.option.setNumber("Mesh.MeshSizeMax", outer_size)
        gmsh.option.setNumber("Mesh.MeshSizeMin", h * .30)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 16)
        if case in ("Columna", "Brida_D1"):
            if case == "Columna":
                z = B["z_cordon"]
                targets = [face["tag"] for face in faces
                           if face["kind"] == "Cone" and face["bounds"][2] > z-.02
                           and face["bounds"][5] < z+6.02]
            else:
                targets = [face["tag"] for face in faces
                           if face["kind"] == "Cylinder"
                           and abs(face["bounds"][3] - face["bounds"][0] - 11) < .02]
            if not targets:
                raise ValueError(f"No se pudieron localizar superficies para refinar {case}")
            fields = gmsh.model.mesh.field
            distance = fields.add("Distance")
            fields.setNumbers(distance, "SurfacesList", targets)
            threshold = fields.add("Threshold")
            for option, value in dict(InField=distance, SizeMin=h, SizeMax=outer_size,
                                      DistMin=5, DistMax=27).items():
                fields.setNumber(threshold, option, value)
            fields.setAsBackgroundMesh(threshold)
        gmsh.model.mesh.generate(3)
        gmsh.write(str(destination.with_suffix(".msh")))
        tags, xyz, _ = gmsh.model.mesh.getNodes()
        points = np.array(xyz).reshape(-1, 3)
        node_index = {int(tag): index for index, tag in enumerate(tags)}

        def nodes(element_type, count, tag=-1):
            _, connectivity = gmsh.model.mesh.getElementsByType(element_type, tag)
            return np.fromiter((node_index[int(i)] for i in connectivity),
                               dtype=np.int32).reshape(-1, count)

        cells = nodes(4, 4)
        for face in faces:
            face["triangles"] = nodes(2, 3, face["tag"])
        return MeshTet(points.T, cells.T), faces
    finally:
        gmsh.finalize()


def plane(face, level, axis=2):
    box = face["bounds"]
    return abs(box[axis] - level) < .015 and abs(box[axis + 3] - level) < .015


def cylinder_at(face, x, diameter):
    box = face["bounds"]
    return (face["kind"] == "Cylinder" and abs((box[0] + box[3]) / 2 - x) < .02
            and abs(box[3] - box[0] - diameter) < .02)


def surface_force(basis, facets, target_force, target_moment=None, reference=None):
    fb = FacetBasis(basis.mesh, basis.elem, facets=facets, intorder=4)
    points, weights = fb.global_coordinates(), fb.dx
    area = weights.sum()
    centroid = np.einsum("ijk,jk->i", points, weights) / area
    force = np.asarray(target_force)
    constant = force / area
    angular = np.zeros(3)
    if target_moment is not None:
        if reference is None:
            reference = centroid
        moment = np.asarray(target_moment) - np.cross(centroid - reference, force)
        pos = points - centroid[:, None, None]
        inertia = np.einsum("ijk,ljk,jk->il", pos, pos, weights)
        angular = np.linalg.solve(np.trace(inertia) * np.eye(3) - inertia, moment)

    @LinearForm
    def load(v, w):
        delta = w.x - centroid[:, None, None]
        traction = constant[:, None, None] + np.cross(angular, delta, axisb=0, axisc=0)
        return np.einsum("ijk,ijk->jk", traction, v)

    return asm(load, fb), float(area)


def select_boundaries(case, mesh, faces, basis):
    face_lookup = {tuple(sorted(facet)): index for index, facet in enumerate(mesh.facets.T)}
    centers = mesh.p[:, mesh.facets].mean(axis=1)

    def facets(selector, restrict=None):
        indices = np.array([face_lookup[tuple(sorted(triangle))]
                            for face in faces if selector(face) for triangle in face["triangles"]], dtype=int)
        if restrict is not None:
            indices = indices[restrict(centers[:, indices])]
        if not indices.size:
            raise ValueError(f"No se encontraron facetas para {case}")
        return np.unique(indices)

    loads = []
    body = np.zeros(basis.N)
    if case == "Columna":
        fixed = facets(lambda f: plane(f, 15))
        loaded = facets(lambda f: plane(f, B["z_carga"]))
        loads.append((loaded, [B["Frx"], B["Fry"], -B["Fz"]],
                      1000 * np.array([B["Mvx"], B["Mvy"], B["Mz"]]), np.array([0, 0, B["z_carga"]])))
    elif case == "Brida_D1":
        fixed = facets(lambda f: plane(f, 0))
        hole_facets = facets(lambda f: f["kind"] == "Cylinder" and abs(f["bounds"][3] - f["bounds"][0] - 11) < .02)
        top = facets(lambda f: plane(f, 25))
        for index in range(1, 7):
            prefix = f"D1_{index}_"
            x, y, vx, vy, w = (B[prefix + key] for key in ("x", "y", "vx", "vy", "w"))
            distance = np.hypot(centers[0] - x, centers[1] - y)
            direction = (centers[0] - x) * vx + (centers[1] - y) * vy
            wall = hole_facets[(distance[hole_facets] < 5.6) & (direction[hole_facets] > 0)]
            footprint = top[(distance[top] > 5.5) & (distance[top] < 10.5)]
            bolt_force = 9.80665 * B["jPa1"] + B["jr1"] / (1 + B["jr1"]) * w
            loads.extend(((wall, [vx, vy, 0], None, None),
                          (footprint, [0, 0, -bolt_force], None, None)))
    elif case in ("Eslabon1", "Eslabon2"):
        first = case == "Eslabon1"
        root_diameters = (37, 62) if first else (20,)
        target_x = 475 if first else 275
        target_diameters = (22, 47) if first else (62, 72)
        fixed = facets(lambda f: any(cylinder_at(f, 0, dia) for dia in root_diameters))
        loaded = facets(lambda f: any(cylinder_at(f, target_x, dia) for dia in target_diameters))
        tip = [B["N2"] if first else B["mp"] * B["gan"],
               B["Vh"] if first else B["Fpx"],
               -(B["vsV"] + B["vdV"]) if first else -B["Faz"]]
        moment = [0, B["Mfv2"] * 1000, B["T2x"] * 1000] if first else None
        loads.append((loaded, tip, moment, None))
        density = 2.77e-6

        @LinearForm
        def inertia(v, w):
            x = (w.x[0] + (0 if first else B["L1"])) / 1000
            radial = B["w1"] ** 2 * x if first else (
                B["w1"] ** 2 * B["L1"] + B["w2"] ** 2 * w.x[0]) / 1000
            return density * (v[0] * radial + v[1] * B["ae"] * x - v[2] * 9.81)

        body = asm(inertia, basis)
    elif case == "Mordaza":
        fixed = facets(lambda f: plane(f, 73.2))
        loaded = facets(lambda f: f["kind"] == "Cylinder" and f["bounds"][5] < -29
                        and f["bounds"][3] < 47.76)
        loads.append((loaded, [B["Nmin"] / .99 * 1.01, B["gFh"] / 2, -B["gFv"] / 2], None, None))
    elif case == "Lengueta":
        fixed = facets(lambda f: plane(f, 67.2))
        loaded = facets(lambda f: f["kind"] == "Cone")
        loads.append((loaded, [-1.01 * B["Nh"], 0, -1.01 * B["F1r"] / 2], None, None))
    elif case == "Arandela":
        fixed = facets(lambda f: plane(f, -25.693))
        loaded = facets(lambda f: plane(f, -22.693),
                        lambda c: (np.hypot(c[0], c[1]) >= 12.5) & (np.hypot(c[0], c[1]) <= 25))
        loads.append((loaded, [0, 0, -B["F2max"]], None, None))
    elif case in ("Eje_A1", "Perno_A2"):
        first = case == "Eje_A1"
        name = "A1" if first else "A2"
        length = 150 if first else 65
        transversal = B["Fhx"] if first else B["N2"]
        fixed = facets(lambda f: plane(f, 0))
        loaded = facets(lambda f: plane(f, length))
        loads.append((loaded,
                      [transversal, 0, -B["Fz"] if first else -B["FaA2"]],
                      [0, B[f"pin{name}_M"]*1000 - transversal*length, B[f"pin{name}_T"]*1000],
                      np.array([0, 0, length])))
    else:  # Tirante axial; el STEP tiene rosca simplificada.
        fixed = facets(lambda f: plane(f, 110.2))
        loaded = facets(lambda f: plane(f, -25.693))
        loads.append((loaded, [0, 0, -B["F2max"]], None, None))
    if any(not group[0].size for group in loads):
        raise ValueError(f"La malla es demasiado gruesa para resolver el contacto distribuido de {case}")
    return fixed, loads, body


def compute(case, h):
    output = HERE / "Resultados" / case
    output.mkdir(parents=True, exist_ok=True)
    root = output / f"h{h:g}".replace(".", "p")
    mesh, faces = mesh_geometry(case, h, root)
    basis = Basis(mesh, ElementVector(ElementTetP2()), intorder=4)
    fixed, loads, applied = select_boundaries(case, mesh, faces, basis)
    loaded_ids, load_area = [], 0.
    for ids, force, moment, reference in loads:
        vector, area = surface_force(basis, ids, force, moment, reference)
        applied += vector
        load_area += area
        loaded_ids.extend(ids)
    material = {
        "Columna": (191230., .29), "Brida_D1": (191230., .29),
        "Eslabon1": (70608., .33), "Eslabon2": (70608., .33), "Mordaza": (69000., .33),
        "Eje_A1": (201036., .29), "Perno_A2": (201036., .29),
    }.get(case, (210000., .30))
    lame, shear = lame_parameters(*material)
    matrix = asm(linear_elasticity(lame, shear), basis)
    free = np.setdiff1d(np.arange(basis.N), basis.get_dofs(facets=fixed).all())
    reduced = matrix[free][:, free].tocsr()
    print(f"{case} h={h:g}: {mesh.nelements} tetraedros, {basis.N} GDL", flush=True)
    from scipy.sparse.linalg import spsolve
    disp = np.zeros(basis.N)
    if basis.N <= 72000:
        disp[free] = spsolve(reduced.tocsc(), applied[free])
        info = 0
    else:
        from pyamg import smoothed_aggregation_solver
        rigid = np.zeros((basis.N, 6))
        axes = np.eye(3)
        for component, indices in enumerate(basis.split_indices()):
            rigid[indices, component] = 1
            local = basis.doflocs[:, indices].T / 100
            for axis in range(3):
                rigid[indices, 3 + axis] = np.cross(axes[axis], local)[:, component]
        hierarchy = smoothed_aggregation_solver(reduced, B=rigid[free], symmetry="symmetric")
        disp[free], info = cg(reduced, applied[free], M=hierarchy.aspreconditioner(),
                              rtol=2e-8, maxiter=1200)
    if info or not np.all(np.isfinite(disp)):
        raise ValueError(f"El solver no convergió: {case}, h={h}, estado {info}")
    residual = matrix @ disp - applied
    parts = basis.split_indices()
    eps = sym_grad(basis.interpolate(disp))
    stress = 2 * shear * eps + lame * np.eye(3)[:, :, None, None] * trace(eps)[None, None, :, :]
    deviator = stress - np.eye(3)[:, :, None, None] * trace(stress)[None, None, :, :] / 3
    vm_q = np.sqrt(1.5 * np.einsum("ijab,ijab->ab", deviator, deviator))
    vol = basis.dx.sum(axis=1)
    vm = (vm_q * basis.dx).sum(axis=1) / vol
    coordinates = mesh.p[:, mesh.t].mean(axis=1)
    radius = np.hypot(coordinates[0], coordinates[1])
    region = {
        "Columna": (coordinates[2] > 40.8) & (coordinates[2] < 45.2)
                   & (radius > 102.3) & (coordinates[2] + radius < 146.8),
        "Mordaza": (coordinates[2] > 45) & (coordinates[2] < 65),
        "Lengueta": (coordinates[2] > 74) & (coordinates[2] < 90),
        "Arandela": radius > 10,
        "Tirante": (coordinates[2] > -20) & (coordinates[2] < 102),
    }.get(case, np.ones(mesh.nelements, dtype=bool))
    if not region.any():
        raise ValueError(f"No hay elementos en la zona de comparación de {case}")
    u = disp[basis.nodal_dofs].T
    load_nodes = np.unique(mesh.facets[:, loaded_ids])
    result = {
        "pieza": case, "h_mm": h, "tetraedros": int(mesh.nelements), "gdl_P2": int(basis.N),
        "E_MPa": material[0], "poisson": material[1], "area_cargada_mm2": load_area,
        "F_N": [float(applied[i].sum()) for i in parts],
        "reaccion_N": [float(residual[i].sum()) for i in parts],
        "residuo_relativo": float(np.linalg.norm(residual[free]) / np.linalg.norm(applied)),
        "desplazamiento_max_mm": float(np.linalg.norm(u, axis=1).max()),
        "desplazamiento_medio_en_carga_mm": u[load_nodes].mean(axis=0).tolist(),
        "von_mises_pico_gauss_MPa": float(vm_q.max()),
        "von_mises_media_region_MPa": float(np.average(vm[region], weights=vol[region])),
        "von_mises_p95_region_MPa": float(np.percentile(vm[region], 95)),
        "elementos_region": int(region.sum()),
    }
    meshio.write(str(root.with_suffix(".vtu")), meshio.Mesh(
        mesh.p.T, [("tetra", mesh.t.T)], point_data={"U_mm": u},
        cell_data={"Von_Mises_MPa": [vm], "Region": [region.astype(int)]},
    ))
    np.savez_compressed(root.with_suffix(".npz"), pts=mesh.p.T, cells=mesh.t.T, u=u, vm=vm,
                        volume=vol, region=region, facets=mesh.facets[:, mesh.boundary_facets()].T,
                        fixed=mesh.facets[:, fixed].T, loaded=mesh.facets[:, loaded_ids].T)
    root.with_suffix(".json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cases", nargs="+", choices=SIZES)
    parser.add_argument("--levels", type=int, default=3, choices=(1, 2, 3))
    parser.add_argument("--size", type=float, help="Usar un único tamaño nominal de malla")
    args = parser.parse_args()
    failed = []
    for piece in args.cases:
        for size in ((args.size,) if args.size is not None else SIZES[piece][:args.levels]):
            try:
                compute(piece, size)
            except Exception as exc:
                print(f"ERROR {piece}, h={size}: {exc}", flush=True)
                failed.append((piece, size))
    if failed:
        raise SystemExit(f"Estudios por completar: {failed}")
