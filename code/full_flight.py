import pandas as pd
from pathlib import Path

folder = Path(__file__).parent

files = [
    ("takeoff_simulation.csv", "Разбег"),
    ("climb_simulation.csv", "Набор высоты"),
    ("cruise_simulation.csv", "Горизонтальный полёт"),
    ("descent_simulation.csv", "Снижение"),
    ("landing_simulation.csv", "Посадочный пробег")
]

frames = []
summary = []

for filename, phase in files:

    data = pd.read_csv(folder / filename)

    if data.empty:
        raise ValueError(f"Пустой файл: {filename}")

    data["phase"] = phase

    first = data.iloc[0]
    last = data.iloc[-1]

    summary.append({
        "phase": phase,
        "duration": last["time"] - first["time"],
        "distance": last["distance"] - first["distance"],
        "fuel_used": first["mass"] - last["mass"]
    })

    frames.append(data)

result = pd.concat(
    frames,
    ignore_index=True
)

result = result.drop_duplicates(
    subset="time",
    keep="last"
)

result = result.reset_index(drop=True)

if not result["time"].is_monotonic_increasing:
    raise ValueError("Нарушен порядок времени")

result.to_csv(
    folder / "full_flight.csv",
    index=False
)

summary = pd.DataFrame(summary)

summary.to_csv(
    folder / "flight_summary.csv",
    index=False
)

print("SPIRIT AV-1 — итоговые результаты")
print("=" * 55)

print(summary.to_string(index=False))

print("=" * 55)

print("Количество измерений:", len(result))

print(
    f"Продолжительность: "
    f"{result['time'].iloc[-1] - result['time'].iloc[0]:.2f} с"
)

print(
    f"Общий путь: "
    f"{result['distance'].iloc[-1] / 1000:.2f} км"
)

print(
    f"Максимальная высота: "
    f"{result['altitude'].max():.2f} м"
)

print(
    f"Расход топлива: "
    f"{result['mass'].iloc[0] - result['mass'].iloc[-1]:.2f} кг"
)

print("=" * 55)
print("Создан файл full_flight.csv")
print("Создан файл flight_summary.csv")