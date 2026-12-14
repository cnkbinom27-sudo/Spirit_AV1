import math
import numpy as np

from parameters import EARTH, B2, MISSION
from physics import aero, thrust_max, mass_rate, normal_force


def ground_rhs(t, state, alpha, T, mu,
               A=B2, P=EARTH, gear=True):

    x, h, V, theta, m = state

    L, D, q = aero(V, h, alpha, gear, A, P)

    N = normal_force(m, L, T, alpha, P)

    dx = V
    dh = 0.0

    dV = (T * math.cos(alpha) - D - mu * N) / m

    dtheta = 0.0
    dm = mass_rate(T, A)

    return np.array([dx, dh, dV, dtheta, dm])


def airborne_rhs(t, state, alpha, T,
                 A=B2, P=EARTH,
                 gear=False, brake=False):

    x, h, V, theta, m = state

    g = P["g"]

    if V <= 0:
        raise ValueError("Скорость должна быть положительной")

    L, D, q = aero(V, h, alpha, gear, A, P, brake)

    dx = V * math.cos(theta)
    dh = V * math.sin(theta)

    dV = (
        T * math.cos(alpha)
        - D
        - m * g * math.sin(theta)
    ) / m

    dtheta = (
        T * math.sin(alpha)
        + L
        - m * g * math.cos(theta)
    ) / (m * V)

    dm = mass_rate(T, A)

    return np.array([dx, dh, dV, dtheta, dm])


if __name__ == "__main__":

    print("SPIRIT AV-1 — проверка динамики")
    print("=" * 50)

    # Проверка движения по полосе
    state_ground = np.array([
        0.0,
        MISSION["h0"],
        0.0,
        0.0,
        B2["m0"]
    ])

    T = thrust_max(MISSION["h0"])

    result_ground = ground_rhs(
        0.0,
        state_ground,
        0.0,
        T,
        B2["mu_roll"]
    )

    print("ДВИЖЕНИЕ ПО ПОЛОСЕ")
    print(f"Горизонтальная скорость: {result_ground[0]:.4f} м/с")
    print(f"Вертикальная скорость: {result_ground[1]:.4f} м/с")
    print(f"Ускорение: {result_ground[2]:.4f} м/с²")
    print(f"Изменение массы: {result_ground[4]:.4f} кг/с")

    print("-" * 50)

    # Проверка движения в воздухе
    state_air = np.array([
        1000.0,
        1500.0,
        110.0,
        math.radians(6.0),
        B2["m0"]
    ])

    result_air = airborne_rhs(
        0.0,
        state_air,
        math.radians(10.0),
        thrust_max(1500.0)
    )

    print("ДВИЖЕНИЕ В ВОЗДУХЕ")
    print(f"Горизонтальная скорость: {result_air[0]:.4f} м/с")
    print(f"Вертикальная скорость: {result_air[1]:.4f} м/с")
    print(f"Ускорение: {result_air[2]:.4f} м/с²")
    print(f"Изменение угла: {math.degrees(result_air[3]):.4f} град/с")
    print(f"Изменение массы: {result_air[4]:.4f} кг/с")

    print("=" * 50)
    print("Проверка завершена!")