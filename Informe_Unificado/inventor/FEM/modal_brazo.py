"""Modelo de elementos finitos de viga para el brazo extendido y sus dos juntas."""
import json
from pathlib import Path

import numpy as np
from scipy.linalg import eigh


HERE = Path(__file__).resolve().parent
B = json.loads((HERE.parents[1] / "calculo/resultados.json").read_text(encoding="utf-8"))["base"]


def matrices(length, stiffness, mass):
    L = length
    K = stiffness / L ** 3 * np.array([
        [12, 6*L, -12, 6*L], [6*L, 4*L**2, -6*L, 2*L**2],
        [-12, -6*L, 12, -6*L], [6*L, 2*L**2, -6*L, 4*L**2],
    ])
    M = mass / 420 * np.array([
        [156, 22*L, 54, -13*L], [22*L, 4*L**2, 13*L, -3*L**2],
        [54, 13*L, 156, -22*L], [-13*L, -3*L**2, -22*L, 4*L**2],
    ])
    return K, M


def solve(elements, plane):
    size = 4 * elements + 3
    stiffness = np.zeros((size, size))
    mass = np.zeros((size, size))
    elbow = 2 * elements
    lengths = [B["L1"] / 1000, B["L2"] / 1000]
    arm_inertia = [B["Iz1"], B["Iz2"]] if plane == "XY" else [B["Ix1"], B["Ix2"]]
    root_k, elbow_k = (B["k1"], B["k2"]) if plane == "XY" else (
        B["EA"] * B["IA1"] / 150 / 1000, B["EA"] * B["IA2s"] / 65 / 1000,
    )
    for arm, (length, moment, total_mass) in enumerate(zip(lengths, arm_inertia, (B["m1"], B["m2"]))):
        nodes = [
            [2*i, 2*i+1] if arm == 0 else ([elbow, elbow+2] if i == 0 else [elbow+2*i+1, elbow+2*i+2])
            for i in range(elements+1)
        ]
        k, m = matrices(length/elements, B["EL"]*moment/1e6, total_mass/elements)
        for i in range(elements):
            index = np.ix_(nodes[i]+nodes[i+1], nodes[i]+nodes[i+1])
            stiffness[index] += k
            mass[index] += m
    stiffness[1, 1] += root_k
    ix = np.ix_([elbow+1, elbow+2], [elbow+1, elbow+2])
    stiffness[ix] += elbow_k * np.array([[1, -1], [-1, 1]])
    tip = size - 2
    mass[tip, tip] += B["mp"]
    free = np.arange(1, size)
    reduced = np.ix_(free, free)
    eig, modes = eigh(stiffness[reduced], mass[reduced], subset_by_index=[0, 3])
    first_mode = np.r_[0., modes[:, 0]]
    positions = np.r_[np.linspace(0, lengths[0], elements+1),
                      lengths[0] + np.linspace(0, lengths[1], elements+1)[1:]]
    translations = np.r_[first_mode[:elbow+1:2], first_mode[elbow+3:tip+1:2]]
    translations /= np.abs(translations).max()
    if translations[-1] < 0:
        translations = -translations
    load = np.zeros(size)
    if plane == "Z":
        load[tip] = -B["Faz"]
        body = (-B["W1"], -B["W2"])
    else:
        load[tip] = B["Fpx"]
        body = (B["F1x"], B["F2x"])
    for arm, (length, total_force) in enumerate(zip(lengths, body)):
        le = length / elements
        if plane == "Z":
            loads = np.tile((total_force/elements)*np.array([.5, le/12, .5, -le/12]), (elements, 1))
        else:
            q = np.array([0., 2*total_force/length]) if arm == 0 else np.array(
                [B["m2"]*B["ae"]*lengths[0]/length, B["m2"]*B["ae"]*sum(lengths)/length]
            )
            qa, qb = np.linspace(*q, elements+1)[:-1], np.linspace(*q, elements+1)[1:]
            loads = np.array([le*(7*qa+3*qb)/20, le**2*(3*qa+2*qb)/60,
                              le*(3*qa+7*qb)/20, -le**2*(2*qa+3*qb)/60]).T
        for i, local in enumerate(loads):
            if arm == 0:
                dofs = [2*i, 2*i+1, 2*i+2, 2*i+3]
            elif i == 0:
                dofs = [elbow, elbow+2, elbow+3, elbow+4]
            else:
                dof = elbow+2*i+1
                dofs = [dof, dof+1, dof+2, dof+3]
            load[dofs] += local
    disp = np.linalg.solve(stiffness[reduced], load[free])
    return dict(elementos_por_eslabon=elements, plano=plane, k_A1_Nm_rad=root_k, k_A2_Nm_rad=elbow_k,
                frecuencias_hz=(np.sqrt(eig) / (2*np.pi)).tolist(),
                flecha_c_mm=float(1000 * disp[elbow-1]), flecha_g_mm=float(1000 * disp[tip-1]),
                modo1_x_mm=(positions*1000).tolist(), modo1_normalizado=translations.tolist())


if __name__ == "__main__":
    results = [solve(n, plane) for n in (4, 8, 16) for plane in ("XY", "Z")]
    output = HERE / "Resultados" / "modal_vigas.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results[-2:], indent=2))
