import math
import numpy as np
import pandas as pd

from pathlib import Path

from parameters import EARTH, B2, MISSION, DT
from physics import aero, thrust_max
from dynamics import ground_rhs
from integrator import rk4_step


def simulate_takeoff():

    t = 0.0

    state = np.array([
        0.0,
        MISSION["h0"],
        0.0,
        0.0,
        B2["m0"]
    ])

    rows = []
    takeoff = False

    while t <= 180:

        x, h, V, theta, m = state

        T = thrust_max(h)

        alpha = B2["alpha_TO"]

        L, D, q = aero(V, h, alpha, True)

        weight = m * EARTH["g"]

        rows.append({
            "time": t,
            "distance": x,
            "altitude": h,
            "speed": V,
            "mass": m,
            "thrust": T,
            "lift": L,
            "drag": D,
            "weight": weight,
            "alpha": math.degrees(alpha),
            "theta": 0.0,
            "pitch": math.degrees(alpha),
            "vertical_speed": 0.0,
            "gear": 1
        })

        if L + T * math.sin(alpha) >= weight:
            takeoff = True
            break

        def equations(time, current_state):

            return ground_rhs(
                time,
                current_state,
                alpha,
                T,
                B2["mu_roll"]
            )

        state = rk4_step(
            equations, t, state, DT
        )

        t += DT

    return pd.DataFrame(rows), takeoff


if __name__ == "__main__":

    folder = Path(__file__).parent

    data, takeoff = simulate_takeoff()

    data.to_csv(
        folder / "takeoff_simulation.csv",
        index=False
    )

    last = data.iloc[-1]

    print("SPIRIT AV-1 — численная модель разбега")
    print("=" * 55)

    print("Отрыв:", "Да" if takeoff else "Нет")

    print(f"Время разбега: {last['time']:.2f} с")
    print(f"Длина разбега: {last['distance']:.2f} м")
    print(f"Скорость: {last['speed']:.2f} м/с")
    print(f"Масса: {last['mass']:.2f} кг")

    print(f"Подъёмная сила: {last['lift'] / 1000:.2f} кН")
    print(f"Сила тяжести: {last['weight'] / 1000:.2f} кН")

    print("=" * 55)
    print("Создан файл takeoff_simulation.csv")