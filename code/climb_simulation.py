import math
import numpy as np
import pandas as pd

from pathlib import Path

from parameters import EARTH, B2, MISSION, DT
from physics import aero, thrust_max, rho
from dynamics import airborne_rhs
from integrator import rk4_step

folder = Path(__file__).parent

takeoff = pd.read_csv(folder / "takeoff_simulation.csv")

last = takeoff.iloc[-1]

t = float(last["time"])

state = np.array([
    last["distance"],
    last["altitude"],
    last["speed"],
    0.0,
    last["mass"]
], dtype=float)

rows = []

start_time = t
start_distance = state[0]
start_altitude = state[1]
start_mass = state[4]


def get_control(state):

    x, h, V, theta, m = state

    T_max = thrust_max(h)

    gear = h < start_altitude + MISSION["h_gear_up"]

    target_speed = MISSION["V_climb"]

    target_theta = MISSION["theta_climb"]

    factor = np.clip(
        (V - last["speed"]) / 25.0,
        0.0,
        1.0
    )

    target_theta *= factor

    theta_rate = np.clip(
        0.5 * (target_theta - theta),
        -math.radians(2),
        math.radians(2)
    )

    required_lift = (
        m * EARTH["g"] * math.cos(theta)
        + m * V * theta_rate
    )

    q = 0.5 * rho(h) * V ** 2

    T = T_max

    # Совместный расчёт угла атаки и тяги
    for _ in range(5):

        alpha = (
            required_lift - q * B2["S"] * B2["CL0"]
        ) / (q * B2["S"] * B2["CLa"] + T)

        alpha = np.clip(
            alpha,
            0.0,
            B2["alpha_max"]
        )

        L, D, q = aero(V, h, alpha, gear)

        acceleration = 0.2 * (target_speed - V)

        required_thrust = (
            D
            + m * EARTH["g"] * math.sin(theta)
            + m * acceleration
        ) / math.cos(alpha)

        T = np.clip(
            required_thrust,
            T_max * B2["T_idle_frac"],
            T_max
        )

    return alpha, T, gear
def equations(t, state):

    alpha, T, gear = get_control(state)

    return airborne_rhs(
        t,
        state,
        alpha,
        T,
        gear=gear
    )


while t - start_time <= 600:

    x, h, V, theta, m = state

    if V <= 0 or m <= B2["m_empty"]:
        break

    if h < start_altitude - 1:
        break

    alpha, T, gear = get_control(state)

    L, D, q = aero(V, h, alpha, gear)

    rows.append({
        "time": t,
        "distance": x,
        "altitude": h,
        "speed": V,
        "mass": m,
        "thrust": T,
        "lift": L,
        "drag": D,
        "alpha": math.degrees(alpha),
        "theta": math.degrees(theta),
        "pitch": math.degrees(theta + alpha),
        "vertical_speed": V * math.sin(theta),
        "gear": int(gear)
    })

    if h >= MISSION["h_cr"]:
        break

    state = rk4_step(
        equations,
        t,
        state,
        DT
    )

    t += DT


data = pd.DataFrame(rows)

data.to_csv(
    folder / "climb_simulation.csv",
    index=False
)

end = data.iloc[-1]

success = end["altitude"] >= MISSION["h_cr"]

print("SPIRIT AV-1 — модель набора высоты")
print("=" * 55)

print("Целевая высота достигнута:", "Да" if success else "Нет")

print(f"Время набора: {end['time'] - start_time:.2f} с")
print(f"Конечная высота: {end['altitude']:.2f} м")
print(f"Конечная скорость: {end['speed']:.2f} м/с")
print(f"Горизонтальный путь: {end['distance'] - start_distance:.2f} м")
print(f"Конечная масса: {end['mass']:.2f} кг")
print(f"Расход топлива: {start_mass - end['mass']:.2f} кг")
print(f"Угол траектории: {end['theta']:.2f} град.")
print(f"Угол атаки: {end['alpha']:.2f} град.")
print(f"Вертикальная скорость: {end['vertical_speed']:.2f} м/с")

print("=" * 55)
print("Создан файл climb_simulation.csv")