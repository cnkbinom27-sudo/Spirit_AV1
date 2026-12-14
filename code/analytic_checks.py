import math

from parameters import EARTH, B2, MISSION
from physics import rho, aero, thrust_max


def analytic_checks(A=B2, P=EARTH, M=MISSION):

    g = P["g"]
    S = A["S"]
    m = A["m0"]

    result = {}

    # Взлёт
    r0 = rho(M["h0"], P)

    CL_TO = A["CL0"] + A["CLa"] * A["alpha_TO"]

    V_LOF = math.sqrt(
        2 * m * g / (r0 * S * CL_TO)
    )

    V_R = M["VR_frac"] * V_LOF

    result["Плотность воздуха на ВПП, кг/м³"] = r0
    result["Скорость отрыва, м/с"] = V_LOF
    result["Скорость подъёма носа, м/с"] = V_R

    T = thrust_max(M["h0"], A, P)

    _, D07, _ = aero(
        0.7 * V_LOF, M["h0"], 0.0, True, A, P
    )

    a_avg = (
        T - D07 - A["mu_roll"] * m * g
    ) / m

    result["Среднее ускорение разбега, м/с²"] = a_avg
    result["Расчётная длина разбега, м"] = V_LOF ** 2 / (2 * a_avg)
    result["Расчётное время разбега, с"] = V_LOF / a_avg

    # Аэродинамическое качество
    K_max = 1 / (
        2 * math.sqrt(A["CD0"] * A["K"])
    )

    CL_best = math.sqrt(A["CD0"] / A["K"])

    result["Максимальное аэродинамическое качество"] = K_max
    result["Наивыгоднейший CL"] = CL_best

    # Горизонтальный полёт
    h = M["h_cr"]
    V = M["V_cr"]

    r = rho(h, P)
    q = 0.5 * r * V ** 2

    CL = m * g / (q * S)
    CD = A["CD0"] + A["K"] * CL ** 2

    alpha = (CL - A["CL0"]) / A["CLa"]

    D = q * S * CD

    result["Плотность на крейсерской высоте"] = r
    result["CL горизонтального полёта"] = CL
    result["Угол атаки, град"] = math.degrees(alpha)
    result["Аэродинамическое качество"] = CL / CD
    result["Необходимая тяга, кН"] = D / 1000
    result["Максимальная тяга, кН"] = thrust_max(h, A, P) / 1000
    result["Расход топлива, кг/с"] = A["c"] * D

    result["Наивыгоднейшая скорость, м/с"] = math.sqrt(
        2 * m * g / (r * S * CL_best)
    )

    result["Минимальное сопротивление, кН"] = (
        m * g / K_max / 1000
    )

    # Набор высоты
    hm = (M["h0"] + M["h_cr"]) / 2
    V = M["V_climb"]

    q = 0.5 * rho(hm, P) * V ** 2

    CL = m * g / (q * S)
    D = q * S * (A["CD0"] + A["K"] * CL ** 2)

    Tm = thrust_max(hm, A, P)

    result["Максимальная скороподъёмность, м/с"] = (
        V * (Tm - D) / (m * g)
    )

    result["Вертикальная скорость при наборе, м/с"] = (
        V * math.sin(M["theta_climb"])
    )

    # Посадка
    CL_max = A["CL0"] + A["CLa"] * A["alpha_max"]

    rr = rho(M["h_rw"], P)

    V_stall = math.sqrt(
        2 * m * g / (rr * S * CL_max)
    )

    result["Скорость сваливания, м/с"] = V_stall

    result["Длина посадочного пробега, м"] = (
        M["V_app"] ** 2 / (2 * A["mu_brake"] * g)
    )

    result["Вертикальная скорость снижения, м/с"] = (
        -M["V_desc"] * math.sin(M["gamma_desc"])
    )

    return result


if __name__ == "__main__":

    print("SPIRIT AV-1 — аналитические расчёты")
    print("=" * 65)

    for name, value in analytic_checks().items():
        print(f"{name:48s} {value:12.4f}")

    print("=" * 65)
    print("Аналитическая проверка завершена!")