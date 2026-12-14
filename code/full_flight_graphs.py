import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from matplotlib.patches import Patch

folder = Path(__file__).parent

data = pd.read_csv(folder / "full_flight.csv")

colors = {
    "Разбег": "#E8B44F",
    "Набор высоты": "#65B891",
    "Горизонтальный полёт": "#6495ED",
    "Снижение": "#B38CD9",
    "Посадочный пробег": "#E57373"
}

fig, axes = plt.subplots(
    4, 2,
    figsize=(16, 12)
)

fig.suptitle(
    "Spirit AV-1 — численная модель полного полёта",
    fontsize=19
)

axes = axes.flatten()

graphs = [
    ("speed", "Скорость", "Скорость, м/с"),
    ("altitude", "Высота", "Высота, м"),
    ("distance", "Пройденный путь", "Путь, м"),
    ("mass", "Масса", "Масса, кг"),
    ("thrust", "Тяга", "Тяга, Н"),
    ("vertical_speed", "Вертикальная скорость", "Скорость, м/с"),
    ("pitch", "Угол тангажа", "Угол, град."),
    ("drag", "Сопротивление", "Сила, Н")
]

for ax, (column, title, ylabel) in zip(axes, graphs):

    ax.plot(
        data["time"],
        data[column],
        color="#174A7E",
        linewidth=1.6
    )

    for phase, color in colors.items():

        part = data[data["phase"] == phase]

        if not part.empty:

            ax.axvspan(
                part["time"].min(),
                part["time"].max(),
                color=color,
                alpha=0.18
            )

    ax.set_title(title)
    if ax in axes[-2:]:
        ax.set_xlabel("Время, с")
    ax.set_ylabel(ylabel)

    ax.ticklabel_format(
        axis="y",
        style="plain",
        useOffset=False
    )

    ax.grid(True, alpha=0.4)

legend = [
    Patch(
        facecolor=color,
        alpha=0.5,
        label=phase
    )
    for phase, color in colors.items()
]

fig.legend(
    handles=legend,
    loc="upper center",
    bbox_to_anchor=(0.5, 0.91),
    ncol=5
)

fig.subplots_adjust(
    left=0.09,
    right=0.97,
    bottom=0.07,
    top=0.82,
    hspace=1.05,
    wspace=0.28
)

plt.savefig(
    folder / "full_flight_graphs.png",
    dpi=300,
    bbox_inches="tight"
)

print("Общие графики построены!")
print("Создан файл full_flight_graphs.png")

plt.show()