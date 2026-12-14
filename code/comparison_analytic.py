import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

folder = Path(__file__).parent

takeoff = pd.read_csv(folder / "takeoff_simulation.csv")
climb = pd.read_csv(folder / "climb_simulation.csv")
cruise = pd.read_csv(folder / "cruise_simulation.csv")
descent = pd.read_csv(folder / "descent_simulation.csv")
landing = pd.read_csv(folder / "landing_simulation.csv")

# Результаты аналитических расчётов
# из analytic_checks.py

parameters = [
    (
        "Скорость отрыва",
        77.4196,
        takeoff["speed"].iloc[-1],
        "м/с"
    ),
    (
        "Длина разбега",
        1373.3436,
        takeoff["distance"].iloc[-1]
        - takeoff["distance"].iloc[0],
        "м"
    ),
    (
        "Время разбега",
        35.4779,
        takeoff["time"].iloc[-1]
        - takeoff["time"].iloc[0],
        "с"
    ),
    (
        "Вертикальная скорость набора",
        11.4981,
        climb["vertical_speed"].iloc[-1],
        "м/с"
    ),
    (
        "Тяга горизонтального полёта",
        59.3685,
        cruise["thrust"].iloc[-1] / 1000,
        "кН"
    ),
    (
        "Длина посадочного пробега",
        1087.3259,
        landing["distance"].iloc[-1]
        - landing["distance"].iloc[0],
        "м"
    )
]

rows = []

for name, analytic, numerical, unit in parameters:

    difference = abs(numerical - analytic)

    relative = difference / abs(analytic) * 100

    rows.append({
        "parameter": name,
        "analytic": analytic,
        "numerical": numerical,
        "difference": difference,
        "relative_error": relative,
        "unit": unit
    })

data = pd.DataFrame(rows)

data.to_csv(
    folder / "analytic_comparison.csv",
    index=False,
    encoding="utf-8-sig"
)

print("SPIRIT AV-1 — сравнительный анализ")
print("=" * 65)

for row in rows:

    print(row["parameter"])

    print(
        f"  Аналитическое: "
        f"{row['analytic']:.4f} {row['unit']}"
    )

    print(
        f"  Численное: "
        f"{row['numerical']:.4f} {row['unit']}"
    )

    print(
        f"  Расхождение: "
        f"{row['relative_error']:.4f} %"
    )

    print("-" * 65)

fig, axes = plt.subplots(
    3, 2,
    figsize=(14, 10)
)

fig.suptitle(
    "Spirit AV-1 — сравнение аналитических "
    "и численных результатов",
    fontsize=17
)

for ax, row in zip(axes.flatten(), rows):

    values = [
        row["analytic"],
        row["numerical"]
    ]

    bars = ax.bar(
        ["Аналитическое", "Численное"],
        values,
        color=["#5470C6", "#59A98C"],
        width=0.5
    )

    ax.set_title(row["parameter"])
    ax.set_ylabel(row["unit"])

    ax.set_ylim(0, max(values) * 1.25)

    ax.bar_label(
        bars,
        fmt="%.2f",
        padding=4
    )

    ax.grid(
        axis="y",
        alpha=0.3
    )

fig.tight_layout(
    rect=[0, 0, 1, 0.94],
    h_pad=3,
    w_pad=3
)

plt.savefig(
    folder / "analytic_comparison.png",
    dpi=300,
    bbox_inches="tight"
)

print("Создан файл analytic_comparison.csv")
print("Создан файл analytic_comparison.png")

plt.show()