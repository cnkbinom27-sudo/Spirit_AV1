import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path


folder = Path(__file__).parent

data = pd.read_csv(
    folder / "simulation_verification.csv"
)

t = data["time"]

fig, axes = plt.subplots(
    2, 2,
    figsize=(13, 8)
)

fig.suptitle(
    "Spirit AV-1 — верификация численной модели",
    fontsize=16
)

axes[0, 0].plot(
    t, data["height"],
    label="Численное решение"
)

axes[0, 0].plot(
    t, data["exact_height"],
    "--",
    label="Точное решение"
)

axes[0, 0].set_title("Высота")
axes[0, 0].set_ylabel("Высота, м")
axes[0, 0].legend()

axes[0, 1].plot(
    t, data["vertical_speed"],
    label="Численное решение"
)

axes[0, 1].plot(
    t, data["exact_speed"],
    "--",
    label="Точное решение"
)

axes[0, 1].set_title("Вертикальная скорость")
axes[0, 1].set_ylabel("Скорость, м/с")
axes[0, 1].legend()

axes[1, 0].plot(
    t, data["height_error"]
)

axes[1, 0].set_title("Погрешность высоты")
axes[1, 0].set_ylabel("Погрешность, м")

axes[1, 1].plot(
    t, data["speed_error"]
)

axes[1, 1].set_title("Погрешность скорости")
axes[1, 1].set_ylabel("Погрешность, м/с")

for ax in axes.flat:

    ax.set_xlabel("Время, с")
    ax.grid(True, alpha=0.4)

fig.tight_layout(
    rect=[0, 0, 1, 0.94]
)

plt.savefig(
    folder / "simulation_verification.png",
    dpi=300,
    bbox_inches="tight"
)

print("Графики построены!")
print("Создан файл simulation_verification.png")

plt.show()