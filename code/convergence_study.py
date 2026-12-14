import re
import sys
import shutil
import tempfile
import subprocess
import pandas as pd

from pathlib import Path

folder = Path(__file__).parent

steps = [0.1, 0.05, 0.025]

scripts = [
    "flight_simulation.py",
    "climb_simulation.py",
    "cruise_simulation.py",
    "descent_simulation.py",
    "landing_simulation.py",
    "full_flight.py"
]

results = []

print("SPIRIT AV-1 — исследование сходимости")
print("=" * 65)

for dt in steps:

    print(f"\nРасчёт с шагом {dt} с...")

    with tempfile.TemporaryDirectory() as temp:

        work = Path(temp)

        for file in folder.glob("*.py"):
            shutil.copy2(file, work / file.name)

        parameters = work / "parameters.py"

        content = parameters.read_text(
            encoding="utf-8"
        )

        content, count = re.subn(
            r"(?m)^DT\s*=.*$",
            f"DT = {dt}",
            content
        )

        if count != 1:
            raise RuntimeError(
                "Не удалось изменить шаг DT"
            )

        parameters.write_text(
            content,
            encoding="utf-8"
        )

        for script in scripts:

            process = subprocess.run(
                [sys.executable, str(work / script)],
                cwd=work,
                capture_output=True,
                text=True,
                errors="replace"
            )

            if process.returncode != 0:

                print(process.stdout)
                print(process.stderr)

                raise RuntimeError(
                    f"Ошибка в {script}"
                )

        data = pd.read_csv(
            work / "full_flight.csv"
        )

        takeoff = pd.read_csv(
            work / "takeoff_simulation.csv"
        )

        descent = pd.read_csv(
            work / "descent_simulation.csv"
        )

        landing = pd.read_csv(
            work / "landing_simulation.csv"
        )

        result = {
            "dt": dt,
            "duration": (
                data["time"].iloc[-1]
                - data["time"].iloc[0]
            ),
            "distance": (
                data["distance"].iloc[-1]
                - data["distance"].iloc[0]
            ),
            "max_altitude": data["altitude"].max(),
            "fuel_used": (
                data["mass"].iloc[0]
                - data["mass"].iloc[-1]
            ),
            "takeoff_distance": (
                takeoff["distance"].iloc[-1]
                - takeoff["distance"].iloc[0]
            ),
            "touchdown_speed": (
                descent["speed"].iloc[-1]
            ),
            "landing_distance": (
                landing["distance"].iloc[-1]
                - landing["distance"].iloc[0]
            )
        }

        results.append(result)

        print("Расчёт завершён!")

        print(
            f"Продолжительность: "
            f"{result['duration']:.4f} с"
        )

        print(
            f"Общий путь: "
            f"{result['distance']:.4f} м"
        )

        print(
            f"Расход топлива: "
            f"{result['fuel_used']:.4f} кг"
        )


table = pd.DataFrame(results)

table.to_csv(
    folder / "convergence_results.csv",
    index=False
)

print("\nИТОГОВЫЕ РЕЗУЛЬТАТЫ")
print("=" * 65)

print(table.to_string(index=False))

print("\nРАСХОЖДЕНИЯ ПРИ УМЕНЬШЕНИИ ШАГА")
print("=" * 65)

names = {
    "duration": "Продолжительность",
    "distance": "Общий путь",
    "max_altitude": "Максимальная высота",
    "fuel_used": "Расход топлива",
    "takeoff_distance": "Длина разбега",
    "touchdown_speed": "Посадочная скорость",
    "landing_distance": "Посадочный пробег"
}

for column, name in names.items():

    d1 = abs(
        table[column].iloc[0]
        - table[column].iloc[1]
    )

    d2 = abs(
        table[column].iloc[1]
        - table[column].iloc[2]
    )

    reference = abs(table[column].iloc[2])

    relative = (
        d2 / reference * 100
        if reference > 0 else 0
    )

    print(name)

    print(f"  0.100 → 0.050: {d1:.6f}")
    print(f"  0.050 → 0.025: {d2:.6f}")
    print(f"  Относительное: {relative:.6f} %")

    print("-" * 65)

print("Создан файл convergence_results.csv")
print("Исследование завершено!")