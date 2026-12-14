"""Campos de tensión de los estudios ya resueltos para el anexo del informe."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.collections import LineCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


HERE = Path(__file__).resolve().parent
CASES = (("Columna", "Columna y filete"), ("Eslabon1", "Primer eslabón"),
         ("Eslabon2", "Segundo eslabón"), ("Mordaza", "Mordaza"))
SCREENS = (
    ("Columna", "Columna y cordón"),
    ("Brida_D1", "Brida D1"),
    ("Eslabon1", "Eslabón 1"),
    ("Eslabon2", "Eslabón 2"),
    ("Mordaza", "Mordaza reforzada"),
    ("Lengueta", "Lengüeta"),
    ("Arandela", "Arandela reforzada"),
    ("Tirante", "Tirante M8"),
    ("Eje_A1", "Eje A1 de estudio"),
    ("Perno_A2", "Perno A2 de estudio"),
)


def load_screen(name):
    output = HERE / "Resultados" / name
    paths = list(output.glob("h*.json"))
    if not paths:
        return None
    rows = [(json.loads(path.read_text(encoding="utf-8")), path) for path in paths]
    info, path = min(rows, key=lambda row: (row[0]["h_mm"], -row[1].stat().st_mtime_ns))
    with np.load(path.with_suffix(".npz")) as data:
        points, cells, facets = data["pts"], data["cells"], data["facets"]
        values, u = data["vm"], data["u"]
    boundary_keys = {tuple(sorted(face)): i for i, face in enumerate(facets)}
    surface_stress = np.empty(len(facets))
    for cell, stress in zip(cells, values):
        a, b, c, d = cell
        for face in ((a,b,c), (a,b,d), (a,c,d), (b,c,d)):
            i = boundary_keys.get(tuple(sorted(face)))
            if i is not None:
                surface_stress[i] = stress
    surface_u = np.linalg.norm(u, axis=1)[facets].mean(axis=1)
    return info, points, facets, surface_stress, surface_u


def view(ax, name, title, mesh, displacement=False):
    if mesh is None:
        ax.set_axis_off()
        return
    info, points, facets, stress, disp = mesh
    scalars = disp if displacement else stress
    vmax = float(scalars.max() if displacement else np.percentile(scalars, 98))
    field = Poly3DCollection(points[facets], linewidth=.06,
                             edgecolors=(0.13, 0.20, 0.26, .25),
                             cmap="plasma" if displacement else "viridis",
                             norm=plt.Normalize(0, vmax))
    field.set_array(scalars)
    field.set_rasterized(True)
    ax.add_collection3d(field)
    minimum, maximum = points.min(axis=0), points.max(axis=0)
    ax.auto_scale_xyz(points[:, 0], points[:, 1], points[:, 2])
    ax.set_box_aspect(np.maximum(maximum - minimum, 1))
    ax.set_title(title, fontsize=12)
    ax.view_init(elev=28, azim=-64 if name.startswith("Eslabon") else -34)
    ax.set_axis_off()
    colorbar = ax.figure.colorbar(field, ax=ax, shrink=.53, pad=.01, extend="neither" if displacement else "max")
    colorbar.set_label("mm" if displacement else "MPa", fontsize=9)


def screen_pdf(meshes):
    directory = HERE / "Mapas_de_color"
    directory.mkdir(exist_ok=True)
    output = directory / "Mapas_FEM_SCARA.pdf"
    with PdfPages(output) as pdf:
        for name, title in SCREENS:
            mesh = meshes[name]
            if mesh is None:
                continue
            info = mesh[0]
            figure, axes = plt.subplots(1, 2, figsize=(11.69, 8.27), subplot_kw={"projection": "3d"})
            figure.suptitle(title, fontsize=22, fontweight="bold", y=.91)
            figure.text(.5, .846, f"Malla nominal h = {info['h_mm']:g} mm   ·   "
                        f"{info['tetraedros']:,} tetraedros   ·   Geometría de Inventor".replace(",", "."),
                        ha="center", fontsize=12)
            view(axes[0], name, "Tensión equivalente de von Mises", mesh)
            view(axes[1], name, "Desplazamiento total", mesh, displacement=True)
            figure.text(.255, .152, f"Pico de Gauss: {info['von_mises_pico_gauss_MPa']:.2f} MPa", ha="center")
            figure.text(.725, .152, f"Máximo nodal: {info['desplazamiento_max_mm']:.5f} mm", ha="center")
            figure.text(.5, .088, "Malla sin deformación amplificada. Escala de tensión hasta p98 de la superficie.",
                        ha="center", color="#425466", fontsize=10)
            figure.text(.5, .057, "Elasticidad lineal P2 · Gmsh + scikit-fem · SCARA Grupo A",
                        ha="center", color="#425466", fontsize=10)
            figure.subplots_adjust(left=.025, right=.93, top=.80, bottom=.19, wspace=.08)
            figure.savefig(directory / f"{name}.png", dpi=180)
            pdf.savefig(figure)
            plt.close(figure)
        modal_path = HERE / "Resultados" / "modal_vigas.json"
        if modal_path.exists():
            records = json.loads(modal_path.read_text(encoding="utf-8"))
            modes = [row for row in records if row["elementos_por_eslabon"] == 16 and "modo1_x_mm" in row]
            if modes:
                figure, axes = plt.subplots(2, 1, figsize=(11.69, 8.27), sharex=True)
                figure.suptitle("Modos del brazo extendido", fontsize=22, fontweight="bold", y=.94)
                for axis, row in zip(axes, modes):
                    x, u = np.array(row["modo1_x_mm"]), np.array(row["modo1_normalizado"])
                    points = np.column_stack((x, u))
                    segments = np.stack((points[:-1], points[1:]), axis=1)
                    line = LineCollection(segments, cmap="plasma", norm=plt.Normalize(0, 1), linewidth=4)
                    line.set_array((np.abs(u[:-1]) + np.abs(u[1:]))/2)
                    axis.add_collection(line)
                    axis.axhline(0, color="#8a9bae", linewidth=.8)
                    axis.axvline(475, color="#8a9bae", linewidth=.8, linestyle="--")
                    axis.set(xlim=(0, 750), ylim=(-.12, 1.1), ylabel="Amplitud normalizada",
                             title=f"Plano {row['plano']} · {row['frecuencias_hz'][0]:.2f} Hz")
                    figure.colorbar(line, ax=axis, pad=.02, label="|u| / máx. |u|")
                axes[-1].set_xlabel("Posición a lo largo del brazo [mm]")
                figure.text(.5, .04, "Modelo de vigas con dos juntas elásticas · forma modal relativa",
                            ha="center", fontsize=10, color="#425466")
                figure.subplots_adjust(left=.11, right=.91, top=.85, bottom=.12, hspace=.44)
                figure.savefig(directory / "Modal_brazo.png", dpi=180)
                pdf.savefig(figure)
                plt.close(figure)
    return output


def main():
    meshes = {name: load_screen(name) for name, _ in SCREENS}
    figure, axes = plt.subplots(2, 2, figsize=(9, 6), subplot_kw={"projection": "3d"})
    for axis, (case, name) in zip(axes.flat, CASES):
        mesh = meshes[case]
        title = f"{name} · h = {mesh[0]['h_mm']:g} mm" if mesh else name
        view(axis, case, title, mesh)
    figure.subplots_adjust(left=.03, right=.94, top=.96, bottom=.04, wspace=.12, hspace=.14)
    figure.savefig(HERE / "campos_fem.png", dpi=205)
    plt.close(figure)
    print(screen_pdf(meshes))


if __name__ == "__main__":
    main()
