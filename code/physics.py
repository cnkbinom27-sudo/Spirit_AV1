import math
from parameters import EARTH, B2


def gravity_force(mass, g):
    return mass * g


def kinetic_energy(mass, speed):
    return mass * speed ** 2 / 2


def velocity_magnitude(vx, vy):
    return math.hypot(vx, vy)


# Плотность атмосферы
def rho(h, P=EARTH):
    return P["rho0"] * math.exp(-h / P["H"])


# Максимальная тяга на заданной высоте
def thrust_max(h, A=B2, P=EARTH):
    return A["T0"] * (rho(h, P) / P["rho0"]) ** A["n_T"]


# Аэродинамические силы
def aero(V, h, alpha, gear, A=B2, P=EARTH, brake=False):
    q = 0.5 * rho(h, P) * V ** 2

    CL = A["CL0"] + A["CLa"] * alpha

    CD = A["CD0"] + A["K"] * CL ** 2

    if gear:
        CD += A["dCD0_gear"]

    if brake:
        CD += A["dCD0_brake"]

    L = q * A["S"] * CL
    D = q * A["S"] * CD

    return L, D, q


# Изменение массы
def mass_rate(T, A=B2):
    return -A["c"] * T


# Реакция опоры
def normal_force(m, L, T, alpha, P=EARTH):
    return max(m * P["g"] - L - T * math.sin(alpha), 0.0)


if __name__ == "__main__":
    print("SPIRIT AV-1 — проверка физического модуля")
    print("=" * 50)

    print(f"Плотность на 775 м: {rho(775):.4f} кг/м³")
    print(f"Плотность на 3000 м: {rho(3000):.4f} кг/м³")

    print(f"Тяга на 775 м: {thrust_max(775)/1000:.2f} кН")
    print(f"Тяга на 3000 м: {thrust_max(3000)/1000:.2f} кН")

    L, D, q = aero(
        100, 0, math.radians(5), False
    )

    print(f"Подъёмная сила: {L/1000:.2f} кН")
    print(f"Сопротивление: {D/1000:.2f} кН")
    print(f"Скоростной напор: {q:.2f} Па")

    print(f"Изменение массы: {mass_rate(B2['T0']):.4f} кг/с")

    print("=" * 50)
    print("Проверка завершена!")