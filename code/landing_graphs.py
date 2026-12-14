import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

folder = Path(__file__).parent

data = pd.read_csv(
    folder / "landing_simulation.csv"
)

t = data["time"]

fig, axes = plt.subplots(
    3, 2,
    figsize=(14, 8)
)

fig.suptitle(
    "Spirit AV-1 — численная модель посадочного пробега",
    fontsize=16
)

axes = axes.flatten()

axes[0].plot(t, data["speed"])
axes[0].set_title("Скорость")
axes[0].set_ylabel("Скорость, м/с")

axes[1].plot(
    t,
    data["distance"] - data["distance"].iloc[0]
)
axes[1].set_title("Посадочный пробег")
axes[1].set_ylabel("Путь, м")

axes[2].plot(t, data["mass"])
axes[2].set_title("Масса")
axes[2].set_ylabel("Масса, кг")

axes[3].plot(t, data["acceleration"])
axes[3].set_title("Ускорение")
axes[3].set_ylabel("Ускорение, м/с²")

axes[4].plot(
    t,
    data["braking_force"] / 1000,
    label="Торможение колёс"
)

axes[4].plot(
    t,
    data["drag"] / 1000,
    label="Сопротивление воздуха"
)

axes[4].set_title("Силы торможения")
axes[4].set_ylabel("Сила, кН")
axes[4].legend()

axes[5].plot(
    t,
    data["lift"] / 1000,
    label="Подъёмная сила"
)

axes[5].plot(
    t,
    data["normal_force"] / 1000,
    label="Реакция опоры"
)

axes[5].plot(
    t,
    data["weight"] / 1000,
    "--",
    label="Сила тяжести"
)

axes[5].set_title("Вертикальные силы")
axes[5].set_ylabel("Сила, кН")
axes[5].legend()

for ax in axes:

    ax.set_xlabel("Время, с")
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
    folder / "landing_graphs.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()