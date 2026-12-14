import math
import numpy as np
import pandas as pd

from pathlib import Path

from parameters import EARTH, B2, MISSION, DT
from physics import aero, thrust_max, rho
from dynamics import airborne_rhs
from integrator import rk4_step

folder = Path(__file__).parent

climb = pd.read_csv(folder / "climb_simulation.csv")
last = climb.iloc[-1]

t = float(last["time"])

state = np.array([
    last["distance"],
    last["altitude"],
    last["speed"],
    math.radians(last["theta"]),
    last["mass"]
], dtype=float)

start_time = t
start_distance = state[0]
start_mass = state[4]

rows = []

# Расчёт точки начала снижения
descent_distance = (
    MISSION["h_cr"] - MISSION["h_rw"]
) / math.tan(MISSION["gamma_desc"])

descent_start = MISSION["x_td"] - descent_distance


def get_control(state):

    x, h, V, theta, m = state

    T_max = thrust_max(h)

    target_speed = MISSION["V_cr"]

    target_theta = np.clip(
        0.0005 * (MISSION["h_cr"] - h),
        -math.radians(5),
        math.radians(5)
    )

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

    for _ in range(5):

        alpha = (
            required_lift
            - q * B2["S"] * B2["CL0"]
        ) / (q * B2["S"] * B2["CLa"] + T)

        alpha = np.clip(
            alpha,
            0.0,
            B2["alpha_max"]
        )

        L, D, q = aero(V, h, alpha, False)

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

    return alpha, T


def equations(t, state):

    alpha, T = get_control(state)

    return airborne_rhs(
        t,
        state,
        alpha,
        T,
        gear=False
    )


while t - start_time <= 1800:

    x, h, V, theta, m = state

    if V <= 0 or m <= B2["m_empty"]:
        break

    if h <= MISSION["h_rw"]:
        break

    alpha, T = get_control(state)

    L, D, q = aero(V, h, alpha, False)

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
        "gear": 0
    })

    if x >= descent_start:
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
    folder / "cruise_simulation.csv",
    index=False
)

end = data.iloc[-1]

print("SPIRIT AV-1 — горизонтальный полёт")
print("=" * 55)

print(f"Продолжительность: {end['time'] - start_time:.2f} с")
print(f"Конечная высота: {end['altitude']:.2f} м")
print(f"Конечная скорость: {end['speed']:.2f} м/с")
print(f"Горизонтальный путь: {end['distance'] - start_distance:.2f} м")
print(f"Общий путь: {end['distance']:.2f} м")
print(f"Конечная масса: {end['mass']:.2f} кг")
print(f"Расход топлива: {start_mass - end['mass']:.2f} кг")
print(f"Угол траектории: {end['theta']:.2f} град.")
print(f"Угол атаки: {end['alpha']:.2f} град.")
print(f"Вертикальная скорость: {end['vertical_speed']:.2f} м/с")
print(f"Конечная тяга: {end['thrust'] / 1000:.2f} кН")

print(f"Расчётная точка начала снижения: {descent_start:.2f} м")
print("Точка достигнута:", "Да" if end["distance"] >= descent_start else "Нет")

print("=" * 55)
print("Создан файл cruise_simulation.csv")