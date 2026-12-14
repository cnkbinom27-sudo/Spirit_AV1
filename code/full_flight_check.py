import numpy as np
import pandas as pd

from pathlib import Path

folder = Path(__file__).parent

files = [
    "takeoff_simulation.csv",
    "climb_simulation.csv",
    "cruise_simulation.csv",
    "descent_simulation.csv",
    "landing_simulation.csv"
]

print("SPIRIT AV-1 — проверка согласованности фаз")
print("=" * 60)

for i in range(len(files) - 1):

    previous = pd.read_csv(folder / files[i])
    following = pd.read_csv(folder / files[i + 1])

    end = previous.iloc[-1]
    start = following.iloc[0]

    print(files[i])
    print("Переход к:", files[i + 1])

    for column in [
        "time",
        "distance",
        "altitude",
        "speed",
        "mass"
    ]:

        difference = abs(
            start[column] - end[column]
        )

        print(
            f"Расхождение {column}: "
            f"{difference:.8f}"
        )

    print("-" * 60)

data = pd.read_csv(folder / "full_flight.csv")

dt = np.diff(data["time"])
dm = np.diff(data["mass"])
dx = np.diff(data["distance"])

print("ОБЩАЯ ПРОВЕРКА")

print(
    "Нарушения порядка времени:",
    np.sum(dt <= 0)
)

print(
    "Случаи увеличения массы:",
    np.sum(dm > 1e-6)
)

print(
    "Случаи уменьшения пути:",
    np.sum(dx < -1e-6)
)

print(
    "Отрицательные скорости:",
    np.sum(data["speed"] < 0)
)

print(
    "Конечная скорость:",
    data["speed"].iloc[-1]
)

print(
    "Пропуски основных параметров:",
    data[
        [
            "time",
            "distance",
            "altitude",
            "speed",
            "mass"
        ]
    ].isna().sum().sum()
)
print("=" * 60)
print("Проверка завершена!")