
import numpy as np

from physics import gravity_force
from integrator import rk4_step

g = 9.81
mass = 10.0
dt = 0.05


def equations(t, state):
    h, v = state

    force = -gravity_force(mass, g)
    acceleration = force / mass

    return np.array([v, acceleration])


t = 0.0
state = np.array([100.0, 0.0])

for i in range(40):
    state = rk4_step(equations, t, state, dt)
    t += dt

h_exact = 100 - g * t ** 2 / 2
v_exact = -g * t

print("Проверка математической модели")
print(f"Время: {t:.2f} с")
print(f"Расчётная высота: {state[0]:.4f} м")
print(f"Точная высота: {h_exact:.4f} м")
print(f"Расчётная скорость: {state[1]:.4f} м/с")
print(f"Точная скорость: {v_exact:.4f} м/с")
print(f"Погрешность высоты: {abs(state[0] - h_exact):.10f}")
print(f"Погрешность скорости: {abs(state[1] - v_exact):.10f}")
