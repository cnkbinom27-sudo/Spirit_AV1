import math
import numpy as np
import pandas as pd

from pathlib import Path

from parameters import EARTH, B2, MISSION, DT
from physics import aero, thrust_max, rho
from dynamics import airborne_rhs
from integrator import rk4_step

folder = Path(__file__).parent

cruise = pd.read_csv(folder / "cruise_simulation.csv")
last = cruise.iloc[-1]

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


def get_control(state):

    x, h, V, theta, m = state

    h_relative = h - MISSION["h_rw"]

    T_max = thrust_max(h)
    T_min = T_max * B2["T_idle_frac"]

    gear = h_relative <= MISSION["h_gear_down"]

    # Заданная скорость снижения
    target_speed = MISSION["V_desc"]

    # Плавный переход к посадочной скорости
    if gear:

        factor = np.clip(
            h_relative / MISSION["h_gear_down"],
            0.0,
            1.0
        )

        target_speed = (
            MISSION["V_app"]
            + factor * (
                MISSION["V_desc"]
                - MISSION["V_app"]
            )
        )

    # Заданный угол снижения
    target_theta = -MISSION["gamma_desc"]

    # Выравнивание перед касанием
    if h_relative <= MISSION["h_flare"]:

        factor = np.clip(
            h_relative / MISSION["h_flare"],
            0.0,
            1.0
        )

        target_theta = -math.radians(
            0.5 + 2.5 * factor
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

    T = T_min

    # Совместный расчёт угла атаки и тяги
    for _ in range(5):

        alpha = (
            required_lift
            - q * B2["S"] * B2["CL0"]
        ) / max(
            q * B2["S"] * B2["CLa"] + T,
            1e-9
        )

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
            T_min,
            T_max
        )

    # Дополнительное аэродинамическое торможение
    required_braking = (
        T * math.cos(alpha)
        - D
        - m * EARTH["g"] * math.sin(theta)
        - m * acceleration
    )

    max_braking = (
        q * B2["S"] * B2["dCD0_brake"]
    )

    braking_drag = np.clip(
        required_braking,
        0.0,
        max_braking
    )

    return alpha, T, gear, braking_drag


def equations(t, state):

    alpha, T, gear, braking_drag = get_control(state)

    derivatives = np.array(
        airborne_rhs(
            t,
            state,
            alpha,
            T,
            gear=gear
        ),
        dtype=float
    )

    # Учитываем дополнительное сопротивление
    # в уравнении изменения скорости
    derivatives[2] -= braking_drag / state[4]

    return derivatives


touchdown = False

while t - start_time <= 1800:

    x, h, V, theta, m = state

    if V <= 0 or m <= B2["m_empty"]:
        break

    alpha, T, gear, braking_drag = get_control(state)

    L, D, q = aero(V, h, alpha, gear)

    total_drag = D + braking_drag

    rows.append({
        "time": t,
        "distance": x,
        "altitude": h,
        "speed": V,
        "mass": m,
        "thrust": T,
        "lift": L,
        "drag": total_drag,
        "alpha": math.degrees(alpha),
        "theta": math.degrees(theta),
        "pitch": math.degrees(theta + alpha),
        "vertical_speed": V * math.sin(theta),
        "gear": int(gear),
        "braking_drag": braking_drag
    })

    if h <= MISSION["h_rw"]:

        touchdown = True
        break

    next_state = rk4_step(
        equations,
        t,
        state,
        DT
    )

    # Уточнение момента касания полосы
    if next_state[1] <= MISSION["h_rw"]:

        fraction = (
            (state[1] - MISSION["h_rw"])
            / (state[1] - next_state[1])
        )

        state = state + fraction * (
            next_state - state
        )

        state[1] = MISSION["h_rw"]

        t += fraction * DT

    else:

        state = next_state
        t += DT


data = pd.DataFrame(rows)

if data.empty:
    raise RuntimeError("Нет данных моделирования снижения")

data.to_csv(
    folder / "descent_simulation.csv",
    index=False
)

end = data.iloc[-1]

print("SPIRIT AV-1 — модель снижения")
print("=" * 55)

print(
    "Касание полосы:",
    "Да" if touchdown else "Нет"
)

print(f"Время снижения: {end['time'] - start_time:.2f} с")
print(f"Конечная высота: {end['altitude']:.2f} м")
print(f"Посадочная скорость: {end['speed']:.2f} м/с")
print(f"Горизонтальный путь: {end['distance'] - start_distance:.2f} м")
print(f"Общий путь: {end['distance']:.2f} м")
print(f"Конечная масса: {end['mass']:.2f} кг")
print(f"Расход топлива: {start_mass - end['mass']:.2f} кг")
print(f"Угол траектории: {end['theta']:.2f} град.")
print(f"Угол атаки: {end['alpha']:.2f} град.")
print(f"Вертикальная скорость: {end['vertical_speed']:.2f} м/с")

print(
    "Шасси:",
    "Выпущены" if end["gear"] else "Убраны"
)

print(
    f"Отклонение точки касания: "
    f"{end['distance'] - MISSION['x_td']:.2f} м"
)

print(
    f"Максимальное дополнительное сопротивление: "
    f"{data['braking_drag'].max() / 1000:.2f} кН"
)

print(
    f"Отклонение посадочной скорости: "
    f"{end['speed'] - MISSION['V_app']:.2f} м/с"
)

print("=" * 55)
print("Создан файл descent_simulation.csv")