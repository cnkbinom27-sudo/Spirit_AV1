import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

folder = Path(__file__).parent

data = pd.read_csv(folder / "cruise_simulation.csv")

t = data["time"]

fig, axes = plt.subplots(3, 2, figsize=(14, 8))

fig.suptitle(
    "Spirit AV-1 — численная модель горизонтального полёта",
    fontsize=16
)

plots = [
    ("speed", "Скорость", "Скорость, м/с"),
    ("altitude", "Высота", "Высота, м"),
    ("mass", "Масса", "Масса, кг"),
    ("thrust", "Тяга", "Тяга, Н"),
    ("vertical_speed", "Вертикальная скорость", "Скорость, м/с"),
    ("pitch", "Угол тангажа", "Угол, град.")
]

for ax, (column, title, ylabel) in zip(axes.flat, plots):

    ax.plot(t, data[column], linewidth=1.5)

    ax.set_title(title)
    ax.set_xlabel("Время, с")
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.5)

fig.subplots_adjust(
    left=0.08,
    right=0.97,
    bottom=0.08,
    top=0.88,
    hspace=0.65,
    wspace=0.25
)

plt.savefig(
    folder / "cruise_simulation.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()