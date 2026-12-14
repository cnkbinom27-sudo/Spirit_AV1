
import numpy as np

def rk4_step(function, t, state, dt):
    state = np.asarray(state, dtype=float)

    k1 = np.asarray(function(t, state))
    k2 = np.asarray(function(t + dt / 2, state + dt * k1 / 2))
    k3 = np.asarray(function(t + dt / 2, state + dt * k2 / 2))
    k4 = np.asarray(function(t + dt, state + dt * k3))

    return state + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)

if __name__ == "__main__":

    def test_function(t, state):
        return np.array([2 * t])

    t = 0.0
    dt = 0.05
    state = np.array([0.0])

    for i in range(200):
        state = rk4_step(test_function, t, state, dt)
        t += dt

    print("Проверка метода Рунге — Кутты")
    print(f"Время: {t:.2f} с")
    print(f"Численное решение: {state[0]:.6f}")
    print("Точное решение: 100.000000")
    print(f"Погрешность: {abs(state[0] - 100):.10f}")