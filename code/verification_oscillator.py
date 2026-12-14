import math
import numpy as np

from integrator import rk4_step


def equations(t, state):
    x, v = state

    return np.array([v, -x])


def test(dt):
    t = 0.0
    state = np.array([1.0, 0.0])

    for i in range(round(10 / dt)):
        state = rk4_step(equations, t, state, dt)
        t += dt

    x_exact = math.cos(t)
    v_exact = -math.sin(t)

    error = np.linalg.norm(
        state - np.array([x_exact, v_exact])
    )

    print(f"Шаг: {dt:.3f} с")
    print(f"Расчётная координата: {state[0]:.10f}")
    print(f"Точная координата: {x_exact:.10f}")
    print(f"Погрешность: {error:.10e}")
    print("-" * 40)

    return error


print("Проверка точности метода Рунге — Кутты")
print("=" * 40)

error1 = test(0.1)
error2 = test(0.05)
error3 = test(0.025)

print(f"Отношение погрешностей: {error1 / error2:.4f}")
print(f"Отношение погрешностей: {error2 / error3:.4f}")