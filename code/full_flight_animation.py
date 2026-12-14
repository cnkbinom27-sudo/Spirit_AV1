import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Polygon

folder = Path(__file__).parent

data = pd.read_csv(folder / "full_flight.csv")

data["vertical_speed"] = data["vertical_speed"].fillna(0)
data["pitch"] = data["pitch"].fillna(0)

x = data["distance"].to_numpy() / 1000
h = data["altitude"].to_numpy()

initial_mass = data["mass"].iloc[0]

fig, ax = plt.subplots(figsize=(14, 8))

fig.suptitle(
    "Spirit AV-1 — визуализация полного полёта",
    fontsize=19
)

ax.plot(
    x, h,
    "--",
    color="lightgray",
    linewidth=2,
    label="Расчётная траектория"
)

ax.axhline(
    3000,
    color="gray",
    linestyle=":",
    label="Крейсерская высота"
)

ax.axhline(
    702,
    color="red",
    linestyle=":",
    alpha=0.5,
    label="Высота посадочной ВПП"
)

ax.set_xlim(-5, x.max() + 5)
ax.set_ylim(0, h.max() + 600)

ax.set_xlabel("Горизонтальный путь, км")
ax.set_ylabel("Высота над уровнем моря, м")

ax.grid(True, alpha=0.3)
ax.legend(loc="upper right")

trajectory, = ax.plot(
    [], [],
    color="#2563EB",
    linewidth=2.5
)

aircraft = Polygon(
    [[0, 0], [0, 0], [0, 0]],
    closed=True,
    facecolor="#263238",
    edgecolor="black",
    zorder=10
)

ax.add_patch(aircraft)

info = ax.text(
    0.025, 0.95,
    "",
    transform=ax.transAxes,
    verticalalignment="top",
    fontsize=11,
    bbox={
        "facecolor": "white",
        "alpha": 0.9,
        "edgecolor": "lightgray",
        "boxstyle": "round,pad=0.6"
    }
)

fig.tight_layout(rect=[0, 0, 1, 0.94])

# Условный силуэт самолёта
shape = np.array([
    [18, 0],
    [-12, 7],
    [-7, 0],
    [-12, -7]
])

frames = np.unique(
    np.linspace(
        0,
        len(data) - 1,
        1000,
        dtype=int
    )
)


def update(i):

    row = data.iloc[i]

    trajectory.set_data(
        x[:i + 1],
        h[:i + 1]
    )

    # Поворот самолёта по углу тангажа
    angle = np.radians(row["pitch"])

    rotation = np.array([
        [np.cos(angle), -np.sin(angle)],
        [np.sin(angle), np.cos(angle)]
    ])

    rotated = shape @ rotation.T

    # Преобразование экранных координат
    center = ax.transData.transform(
        (x[i], h[i])
    )

    vertices = ax.transData.inverted().transform(
        rotated + center
    )

    aircraft.set_xy(vertices)

    fuel_used = initial_mass - row["mass"]

    phase = row.get("phase", "")

    info.set_text(
        f"Фаза: {phase}\n"
        f"Время: {row['time']:.1f} с\n"
        f"Скорость: {row['speed']:.2f} м/с\n"
        f"Высота: {row['altitude']:.2f} м\n"
        f"Путь: {x[i]:.2f} км\n"
        f"Масса: {row['mass']:.2f} кг\n"
        f"Тяга: {row['thrust'] / 1000:.2f} кН\n"
        f"Тангаж: {row['pitch']:.2f} град.\n"
        f"Расход топлива: {fuel_used:.2f} кг"
    )

    return trajectory, aircraft, info


animation = FuncAnimation(
    fig,
    update,
    frames=frames,
    interval=25,
    blit=False,
    repeat=True
)

print("SPIRIT AV-1 — анимация полного полёта")
print("=" * 55)
print(f"Количество измерений: {len(data)}")
print(f"Количество кадров: {len(frames)}")
print(f"Продолжительность полёта: {data['time'].max():.2f} с")
print(f"Общий путь: {x.max():.2f} км")
print("Анимация запущена!")
print("=" * 55)

plt.show()