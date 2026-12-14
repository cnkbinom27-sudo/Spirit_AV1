import math
import numpy as np
import pandas as pd

from pathlib import Path

from parameters import EARTH, B2, MISSION, DT
from physics import aero, thrust_max
from integrator import rk4_step

folder = Path(__file__).parent

descent = pd.read_csv(folder / "descent_simulation.csv")
last = descent.iloc[-1]

if abs(last["altitude"] - MISSION["h_rw"]) > 0.01:
    raise RuntimeError("Самолёт не достиг полосы")

t = float(last["time"])

state = np.array([
    last["distance"],
    last["speed"] * math.cos(
        math.radians(last["theta"])
    ),
    last["mass"]
], dtype=float)

start_time = t
start_distance = state[0]
start_mass = state[2]

h = MISSION["h_rw"]

initial_alpha = math.radians(last["alpha"])

rows = []


def get_forces(t, state):

    x, V, m = state

    V = max(V, 0.0)

    # Плавное опускание носа
    alpha = initial_alpha * math.exp(
        -(t - start_time) / 3.0
    )

    T = thrust_max(h) * B2["T_idle_frac"]

    L, D, q = aero(V, h, alpha, True)

    # Аэродинамическое торможение
    D += q * B2["S"] * B2["dCD0_brake"]

    W = m * EARTH["g"]

    # Реакция опоры
    N = max(
        W - L - T * math.sin(alpha),
        0.0
    )

    # Торможение колёс
    F_brake = B2["mu_brake"] * N

    acceleration = (
        T * math.cos(alpha)
        - D
        - F_brake
    ) / m

    return alpha, T, L, D, W, N, F_brake, acceleration


def equations(t, state):

    x, V, m = state

    alpha, T, L, D, W, N, F_brake, a = get_forces(
        t, state
    )

    return np.array([
        max(V, 0.0),
        a,
        -B2["c"] * T
    ])


stopped = False

while t - start_time <= 300:

    x, V, m = state

    alpha, T, L, D, W, N, F_brake, a = get_forces(
        t, state
    )

    rows.append({
        "time": t,
        "distance": x,
        "altitude": h,
        "speed": max(V, 0.0),
        "mass": m,
        "thrust": T,
        "lift": L,
        "drag": D,
        "weight": W,
        "normal_force": N,
        "braking_force": F_brake,
        "acceleration": a,
        "alpha": math.degrees(alpha),
        "theta": 0.0,
        "pitch": math.degrees(alpha),
        "vertical_speed": 0.0,
        "gear": 1
    })

    if V <= 0:

        stopped = True
        break

    next_state = rk4_step(
        equations,
        t,
        state,
        DT
    )

    # Уточнение момента полной остановки
    if next_state[1] <= 0:

        fraction = (
            state[1]
            / (state[1] - next_state[1])
        )

        state = state + fraction * (
            next_state - state
        )

        state[1] = 0.0

        t += fraction * DT

    else:

        state = next_state
        t += DT


data = pd.DataFrame(rows)

data.to_csv(
    folder / "landing_simulation.csv",
    index=False
)

end = data.iloc[-1]

print("SPIRIT AV-1 — посадочный пробег")
print("=" * 55)

print(
    "Полная остановка:",
    "Да" if stopped else "Нет"
)

print(f"Начальная скорость: {data['speed'].iloc[0]:.2f} м/с")
print(f"Конечная скорость: {end['speed']:.2f} м/с")
print(f"Время пробега: {end['time'] - start_time:.2f} с")
print(f"Длина пробега: {end['distance'] - start_distance:.2f} м")
print(f"Общий путь: {end['distance']:.2f} м")
print(f"Конечная масса: {end['mass']:.2f} кг")
print(f"Расход топлива: {start_mass - end['mass']:.2f} кг")

print(
    f"Максимальное замедление: "
    f"{-data['acceleration'].min():.2f} м/с²"
)

print("=" * 55)
print("Создан файл landing_simulation.csv")