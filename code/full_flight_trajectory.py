import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from parameters import MISSION

folder = Path(__file__).parent

data = pd.read_csv(folder / "full_flight.csv")

colors = {
    "Разбег": "#E8B44F",
    "Набор высоты": "#279B65",
    "Горизонтальный полёт": "#3478C4",
    "Снижение": "#9467BD",
    "Посадочный пробег": "#D9534F"
}

fig, ax = plt.subplots(figsize=(15, 7))

for phase, color in colors.items():

    part = data[data["phase"] == phase]

    if part.empty:
        continue

    ax.plot(
        part["distance"] / 1000,
        part["altitude"],
        color=color,
        linewidth=2.5,
        label=phase
    )

    ax.scatter(
        part["distance"].iloc[0] / 1000,
        part["altitude"].iloc[0],
        color=color,
        s=50,
        zorder=5
    )

ax.scatter(
    data["distance"].iloc[-1] / 1000,
    data["altitude"].iloc[-1],
    color="black",
    s=60,
    label="Полная остановка",
    zorder=5
)

ax.axhline(
    MISSION["h_cr"],
    color="gray",
    linestyle="--",
    alpha=0.5,
    label="Крейсерская высота"
)

ax.axhline(
    MISSION["h_rw"],
    color="brown",
    linestyle=":",
    alpha=0.5,
    label="Высота посадочной ВПП"
)

ax.set_title(
    "Spirit AV-1 — траектория полного полёта",
    fontsize=18
)

ax.set_xlabel("Горизонтальный путь, км")
ax.set_ylabel("Высота над уровнем моря, м")

ax.grid(True, alpha=0.4)
ax.legend(loc="upper left")

ax.set_ylim(bottom=0)

plt.tight_layout()

plt.savefig(
    folder / "full_flight_trajectory.png",
    dpi=300,
    bbox_inches="tight"
)

print("Полная траектория построена!")
print("Создан файл full_flight_trajectory.png")

plt.show()