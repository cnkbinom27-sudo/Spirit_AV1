import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

folder = Path(__file__).parent

data = pd.read_csv(
    folder / "convergence_results.csv"
)

data = data.sort_values("dt")

fig, axes = plt.subplots(
    3, 2,
    figsize=(14, 10)
)

fig.suptitle(
    "Spirit AV-1 — исследование сходимости",
    fontsize=18
)

graphs = [
    ("duration", "Продолжительность", "Время, с"),
    ("distance", "Общий путь", "Путь, м"),
    ("max_altitude", "Максимальная высота", "Высота, м"),
    ("fuel_used", "Расход топлива", "Масса, кг"),
    ("takeoff_distance", "Длина разбега", "Путь, м"),
    ("landing_distance", "Посадочный пробег", "Путь, м")
]

for ax, (column, title, ylabel) in zip(
    axes.flatten(), graphs
):

    ax.plot(
        data["dt"],
        data[column],
        marker="o",
        linewidth=1.8
    )

    ax.set_title(title)
    ax.set_xlabel("Шаг интегрирования, с")
    ax.set_ylabel(ylabel)

    ax.set_xticks(data["dt"])

    ax.ticklabel_format(
        axis="y",
        style="plain",
        useOffset=False
    )

    ax.grid(True, alpha=0.4)

fig.tight_layout(
    rect=[0, 0, 1, 0.94],
    h_pad=2.5,
    w_pad=2.5
)

plt.savefig(
    folder / "convergence_graphs.png",
    dpi=300,
    bbox_inches="tight"
)

print("Графики сходимости построены!")
print("Создан файл convergence_graphs.png")

plt.show()