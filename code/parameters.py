
import math

# Параметры Земли
EARTH = {
    "g": 9.81,
    "rho0": 1.225,
    "H": 9400.0,
    "R": 6371000.0
}

# Параметры самолёта B-2 Spirit
B2 = {
    "m0": 115000.0,
    "m_empty": 71700.0,
    "S": 478.0,
    "b": 52.4,
    "T0": 307800.0,
    "n_T": 0.7,
    "T_idle_frac": 0.05,
    "c": 1.84e-5,

    "CD0": 0.0065,
    "dCD0_gear": 0.015,
    "dCD0_brake": 0.020,
    "K": 0.1017,
    "CLa": 4.0,
    "CL0": 0.0,

    "alpha_TO": math.radians(10.0),
    "alpha_max": math.radians(14.0),

    "mu_roll": 0.02,
    "mu_brake": 0.30
}

# Учебный профиль полёта
MISSION = {
    "h0": 775.0,
    "h_rw": 702.0,
    "h_cr": 3000.0,

    "V_climb": 110.0,
    "V_cr": 130.0,
    "V_desc": 100.0,
    "V_app": 80.0,

    "theta_climb": math.radians(6.0),
    "gamma_desc": math.radians(3.0),

    "x_td": 100000.0,
    "h_gear_up": 150.0,
    "h_gear_down": 600.0,
    "h_flare": 20.0,
    "VR_frac": 0.95
}

# Коэффициенты управления
K_TH = 0.5
THDOT_MAX = math.radians(2.0)
K_H = 0.0005
K_V = 0.2

# Параметры численного интегрирования
DT = 0.05
T_END = 4 * 3600

if __name__ == "__main__":
    print("Параметры Spirit AV-1 загружены!")
    print("Начальная масса:", B2["m0"], "кг")
    print("Площадь крыла:", B2["S"], "м²")
    print("Максимальная тяга:", B2["T0"], "Н")
    print("Шаг интегрирования:", DT, "с")
