"""Contraste independiente de la cinemática, el traslado y la precarga R01."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
STATES = json.loads((HERE / "resultados.json").read_text(encoding="utf-8"))
BASE = STATES["base"]
G = 9.81
KGF = 9.80665


def check(name, calculated, target, checks, atol=1e-4):
    lhs, rhs = np.atleast_1d(calculated), np.atleast_1d(target)
    if not np.allclose(lhs, rhs, rtol=1e-8, atol=atol):
        raise AssertionError(f"{name}: {lhs.tolist()} contra {rhs.tolist()}")
    checks[name] = {"independiente": lhs.tolist(), "motor": rhs.tolist()}


def trajectory(t):
    lengths = np.array([475., 275.]) / 1000
    phases = np.radians([80, 97.5]) + np.radians([290, 290 + 315]) * t - np.radians(950*3) * t**2/2
    segments = lengths[:, None] * np.column_stack((np.cos(phases), np.sin(phases)))
    return np.array([segments[0]/2, segments[0]+segments[1]/2, segments.sum(axis=0)])


def main():
    d = BASE
    checks = {}
    h = 1e-4
    positions = trajectory(0)
    acceleration = (-trajectory(2*h) + 16*trajectory(h) - 30*positions +
                    16*trajectory(-h) - trajectory(-2*h))/(12*h*h)
    masses = np.array([16.6*.475, 11.5*.275, d["m_zg"] + 3])
    inertia = -masses[:, None] * acceleration
    horizontal = inertia.sum(axis=0)
    check("Fuerza en planta por derivada de posiciones", horizontal, [d["Frx"], d["Fry"]], checks)
    torque = np.sum(positions[:, 0]*inertia[:, 1] - positions[:, 1]*inertia[:, 0])
    spin = np.radians(950*3)*(masses[0]*.475**2 + masses[1]*.275**2)/12
    check("Torsión A1 a partir de las tres fuerzas y el giro propio", torque + spin, d["Mz"], checks)
    mass_centers = np.column_stack((positions, np.zeros(3)))
    weights = np.column_stack((np.zeros((3, 2)), -masses*G))
    upper_moment = np.sum(np.cross(mass_centers, weights), axis=0)
    arm = 60. - 18. + 17.          # eje del brazo sobre D2: L_v - B(32007X) + plato de la caja (Guia 4, p. 2)
    for joint, radius, height in ((1, 130., arm + 255.), (2, 120., arm)):
        theta = np.arange(6) * np.pi/3
        coordinates = radius * np.column_stack((np.cos(theta), np.sin(theta)))
        x, y = coordinates.T
        flange_moment = upper_moment + np.cross([0, 0, height/1000], [*horizontal, 0])
        load = np.array([-masses.sum()*G, flange_moment[0]*1000, flange_moment[1]*1000])
        matrix = np.array([np.ones(6), y, -x])
        axial = np.linalg.lstsq(matrix, load, rcond=None)[0]
        shear = horizontal / 6 + (torque+spin)*1000 * np.column_stack((-y, x)) / np.sum(x*x+y*y)
        w = np.array([d[f"D{joint}_{p}_w"] for p in range(1, 7)])
        v = np.array([[d[f"D{joint}_{p}_vx"], d[f"D{joint}_{p}_vy"]] for p in range(1, 7)])
        check(f"D{joint} equilibrio de los seis W", axial, w, checks)
        check(f"D{joint} equilibrio de los doce componentes de corte", shear.ravel(), v.ravel(), checks)
        fractions = np.maximum(axial, 0)/(1+d[f"jr{joint}"])
        required = np.max(np.linalg.norm(shear, axis=1)/.15 + fractions) / KGF
        check(f"D{joint} precarga por posición", required, d[f"jPr{joint}"], checks)
    output = HERE / "contraste_revision_R01.json"
    output.write_text(json.dumps(checks, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{len(checks)} contrastes de la revisión guardados en {output.name}")


if __name__ == "__main__":
    main()
