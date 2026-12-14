from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

folder = Path(__file__).parent

data = pd.read_csv(folder / "takeoff_simulation.csv")

t = data["time"]

fig, axes = plt.subplots(3, 2, figsize=(14, 8))

fig.suptitle(
    "Spirit AV-1 — численная модель разбега",
    fontsize=16
)

graphs = [
    ("speed", "Скорость", "Скорость, м/с"),
    ("distance", "Пройденный путь", "Путь, м"),
    ("mass", "Масса", "Масса, кг"),
    ("thrust", "Тяга", "Тяга, Н"),
    ("drag", "Сопротивление", "Сила, Н")
]

for ax, (column, title, ylabel) in zip(
        axes.flat, graphs):

    ax.plot(t, data[column], linewidth=1.5)
    ax.set_title(title)
    ax.set_xlabel("Время, с")
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.5)

ax = axes.flat[5]

ax.plot(
    t,
    data["lift"] / 1000,
    label="Подъёмная сила"
)

ax.plot(
    t,
    data["weight"] / 1000,
    "--",
    label="Сила тяжести"
)

ax.set_title("Вертикальные силы")
ax.set_xlabel("Время, с")
ax.set_ylabel("Сила, кН")
ax.legend()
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
    folder / "takeoff_simulation.png",
    dpi=300,
    bbox_inches="tight"
)

print("Графики численного разбега построены!")
print("Создан файл takeoff_simulation.png")

plt.show()