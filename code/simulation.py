import numpy as np
import pandas as pd

from pathlib import Path
from parameters import DT, EARTH
from integrator import rk4_step


def equations(t, state):

    h, v = state

    return np.array([
        v,
        -EARTH["g"]
    ])


def simulate():

    t = 0.0

    state = np.array([100.0, 0.0])

    rows = []

    for i in range(41):

        h, v = state

        h_exact = 100 - EARTH["g"] * t ** 2 / 2
        v_exact = -EARTH["g"] * t

        rows.append({
            "time": t,
            "height": h,
            "vertical_speed": v,
            "exact_height": h_exact,
            "exact_speed": v_exact,
            "height_error": abs(h - h_exact),
            "speed_error": abs(v - v_exact)
        })

        state = rk4_step(
            equations, t, state, DT
        )

        t += DT

    return pd.DataFrame(rows)


if __name__ == "__main__":

    folder = Path(__file__).parent

    data = simulate()

    data.to_csv(
        folder / "simulation_verification.csv",
        index=False
    )

    print("SPIRIT AV-1 — проверка интегрирования")
    print("=" * 50)

    print("Количество измерений:", len(data))

    print(
        "Конечная высота:",
        round(data["height"].iloc[-1], 4),
        "м"
    )

    print(
        "Максимальная погрешность высоты:",
        data["height_error"].max()
    )

    print(
        "Максимальная погрешность скорости:",
        data["speed_error"].max()
    )

    print("Создан файл simulation_verification.csv")
    print("=" * 50)