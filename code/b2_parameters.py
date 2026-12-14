"""Read basic B-2 craft parameters from KSP through kRPC 0.5.4.

Run only after the aircraft has been launched and is active in the Flight scene.
The script does not change the vessel or its controls.
"""
from pathlib import Path
import sys

try:
    import krpc
except ImportError:
    print("Не найдена библиотека krpc. Установи её командой: py -m pip install \"krpc==0.5.4\"")
    sys.exit(1)

conn = None
try:
    print("Подключаюсь к KSP на 127.0.0.1:50000...")
    conn = krpc.connect(
        name="B2 parameter check",
        address="127.0.0.1",
        rpc_port=50000,
        stream_port=50001,
    )

    vessel = conn.space_center.active_vessel
    if vessel is None:
        raise RuntimeError(
            "KSP подключена, но активный аппарат не найден. "
            "Сначала загрузи B-2 и нажми 'Запуск', чтобы он оказался на ВПП."
        )

    engines = vessel.parts.engines
    lines = [
        "B-2 / KSP: ИСХОДНЫЕ ПАРАМЕТРЫ",
        "",
        f"Название аппарата: {vessel.name}",
        f"Планета: {vessel.orbit.body.name}",
        f"Масса с ресурсами: {vessel.mass:.3f} kg",
        f"Сухая масса (без ресурсов): {vessel.dry_mass:.3f} kg",
        f"Текущая тяга: {vessel.thrust:.3f} N",
        f"Доступная тяга активных двигателей: {vessel.available_thrust:.3f} N",
        f"Максимальная тяга активных двигателей: {vessel.max_thrust:.3f} N",
        f"Всего деталей: {len(vessel.parts.all)}",
        f"Элементов в списке двигателей kRPC: {len(engines)}",
        f"Колёс: {len(vessel.parts.wheels)}",
        f"Рулевых поверхностей: {len(vessel.parts.control_surfaces)}",
        f"Воздухозаборников: {len(vessel.parts.intakes)}",
        "",
        "ДВИГАТЕЛИ / УСТРОЙСТВА, СОЗДАЮЩИЕ ТЯГУ",
    ]

    for i, engine in enumerate(engines, start=1):
        lines.extend([
            f"{i}. {engine.part.title}",
            f"   Активен: {engine.active}",
            f"   Текущая тяга: {engine.thrust:.3f} N",
            f"   Доступная тяга сейчас: {engine.available_thrust:.3f} N",
            f"   Максимальная тяга: {engine.max_thrust:.3f} N",
            f"   Топливо: {', '.join(engine.propellant_names)}",
        ])

    report = "\n".join(lines)
    output_path = Path(__file__).with_name("b2_parameters.txt")
    output_path.write_text(report, encoding="utf-8")

    print("\n" + report)
    print(f"\nГотово. Отчёт сохранён сюда:\n{output_path}")

except Exception as exc:
    print("\nНе удалось получить параметры.")
    print(f"Причина: {exc}")
    print("Проверь: игра запущена, kRPC Server включён, B-2 находится на ВПП.")
    sys.exit(2)
finally:
    if conn is not None:
        conn.close()
