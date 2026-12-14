# B-2 flight telemetry recorder for KSP 1.12.3 + kRPC 0.5.4
# Place this file in the B2_KSP_Project folder.
# It writes a timestamped CSV in the same folder and samples at a target 5 Hz.

import csv
import math
import sys
import time
from datetime import datetime
from pathlib import Path

import krpc

FREQUENCY_HZ = 5.0
INTERVAL_S = 1.0 / FREQUENCY_HZ
OUTPUT_DIR = Path(__file__).resolve().parent


def vector_magnitude(vector):
    return math.sqrt(sum(float(component) ** 2 for component in vector))


def main():
    output_path = OUTPUT_DIR / f"flight_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    conn = None

    try:
        print("Подключение к KSP: 127.0.0.1, RPC 50000, stream 50001")
        conn = krpc.connect(
            name="B2 telemetry recorder",
            address="127.0.0.1",
            rpc_port=50000,
            stream_port=50001,
        )
        print("Версия сервера kRPC:", conn.krpc.get_status().version)

        vessel = conn.space_center.active_vessel
        if vessel is None:
            print("ОШИБКА: активный самолёт не найден. Запусти B-2 на ВПП.")
            return 2

        body = vessel.orbit.body
        # Rotating body frame gives speed relative to Kerbin's surface.
        flight = vessel.flight(body.reference_frame)
        control = vessel.control

        print("Самолёт:", vessel.name)
        print("Планета:", body.name)
        print("Начальная масса: %.1f кг" % vessel.mass)
        print("Двигателей:", len(vessel.parts.engines))
        print("Файл CSV:", output_path)
        print("\nПоставь самолёт на ВПП, включи тормоза (B), тяга 0 (X).")
        input("Когда будешь готова начать запись ДО разбега, нажми Enter здесь. ")

        # Streams reduce the number of repeated RPC calls during recording.
        objects_and_fields = {
            "mission_elapsed_s": (vessel, "met"),
            "situation": (vessel, "situation"),
            "mass_kg": (vessel, "mass"),
            "dry_mass_kg": (vessel, "dry_mass"),
            "surface_altitude_m": (flight, "surface_altitude"),
            "mean_altitude_m": (flight, "mean_altitude"),
            "speed_surface_m_s": (flight, "speed"),
            "horizontal_speed_m_s": (flight, "horizontal_speed"),
            "vertical_speed_m_s": (flight, "vertical_speed"),
            "pitch_deg": (flight, "pitch"),
            "heading_deg": (flight, "heading"),
            "roll_deg": (flight, "roll"),
            "angle_of_attack_deg": (flight, "angle_of_attack"),
            "sideslip_angle_deg": (flight, "sideslip_angle"),
            "throttle_0_1": (control, "throttle"),
            "thrust_N": (vessel, "thrust"),
            "available_thrust_N": (vessel, "available_thrust"),
            "max_thrust_N": (vessel, "max_thrust"),
            "air_density_kg_m3": (flight, "atmosphere_density"),
            "dynamic_pressure_Pa": (flight, "dynamic_pressure"),
            "lift_vector": (flight, "lift"),
            "drag_vector": (flight, "drag"),
            "mach": (flight, "mach"),
            "latitude_deg": (flight, "latitude"),
            "longitude_deg": (flight, "longitude"),
        }
        streams = {
            key: conn.add_stream(getattr, obj, field)
            for key, (obj, field) in objects_and_fields.items()
        }

        columns = [
            "timestamp_local_iso", "elapsed_s", "mission_elapsed_s", "vessel_name", "situation",
            "mass_kg", "dry_mass_kg", "surface_altitude_m", "mean_altitude_m",
            "speed_surface_m_s", "horizontal_speed_m_s", "vertical_speed_m_s",
            "pitch_deg", "heading_deg", "roll_deg", "angle_of_attack_deg", "sideslip_angle_deg",
            "throttle_0_1", "thrust_N", "available_thrust_N", "max_thrust_N",
            "air_density_kg_m3", "dynamic_pressure_Pa", "lift_magnitude_N", "drag_magnitude_N",
            "mach", "latitude_deg", "longitude_deg", "fuel_flow_kg_s_est",
        ]

        start_clock = time.perf_counter()
        previous_clock = None
        previous_mass = None
        rows = 0

        with output_path.open("w", newline="", encoding="utf-8-sig") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=columns)
            writer.writeheader()
            csv_file.flush()

            print("\nЗАПИСЬ НАЧАЛАСЬ. Переключись в KSP и выполняй эксперимент.")
            print("После посадки вернись в это окно командной строки и нажми Ctrl+C.")

            while True:
                sample_clock = time.perf_counter()
                values = {key: stream() for key, stream in streams.items()}
                current_mass = float(values["mass_kg"])

                fuel_flow = ""
                if previous_clock is not None and previous_mass is not None:
                    dt = sample_clock - previous_clock
                    if dt > 0:
                        # Positive value means mass is being consumed; this is a finite-difference estimate.
                        fuel_flow = (previous_mass - current_mass) / dt

                row = {
                    "timestamp_local_iso": datetime.now().astimezone().isoformat(timespec="milliseconds"),
                    "elapsed_s": round(sample_clock - start_clock, 3),
                    "mission_elapsed_s": float(values["mission_elapsed_s"]),
                    "vessel_name": vessel.name,
                    "situation": str(values["situation"]),
                    "mass_kg": current_mass,
                    "dry_mass_kg": float(values["dry_mass_kg"]),
                    "surface_altitude_m": float(values["surface_altitude_m"]),
                    "mean_altitude_m": float(values["mean_altitude_m"]),
                    "speed_surface_m_s": float(values["speed_surface_m_s"]),
                    "horizontal_speed_m_s": float(values["horizontal_speed_m_s"]),
                    "vertical_speed_m_s": float(values["vertical_speed_m_s"]),
                    "pitch_deg": float(values["pitch_deg"]),
                    "heading_deg": float(values["heading_deg"]),
                    "roll_deg": float(values["roll_deg"]),
                    "angle_of_attack_deg": float(values["angle_of_attack_deg"]),
                    "sideslip_angle_deg": float(values["sideslip_angle_deg"]),
                    "throttle_0_1": float(values["throttle_0_1"]),
                    "thrust_N": float(values["thrust_N"]),
                    "available_thrust_N": float(values["available_thrust_N"]),
                    "max_thrust_N": float(values["max_thrust_N"]),
                    "air_density_kg_m3": float(values["air_density_kg_m3"]),
                    "dynamic_pressure_Pa": float(values["dynamic_pressure_Pa"]),
                    "lift_magnitude_N": vector_magnitude(values["lift_vector"]),
                    "drag_magnitude_N": vector_magnitude(values["drag_vector"]),
                    "mach": float(values["mach"]),
                    "latitude_deg": float(values["latitude_deg"]),
                    "longitude_deg": float(values["longitude_deg"]),
                    "fuel_flow_kg_s_est": fuel_flow,
                }

                writer.writerow(row)
                csv_file.flush()
                rows += 1
                previous_clock = sample_clock
                previous_mass = current_mass

                if rows % int(FREQUENCY_HZ) == 0:
                    print(
                        "t={:.1f} s | V={:.1f} m/s | h={:.1f} m | m={:.1f} kg | alpha={:.2f} deg".format(
                            row["elapsed_s"], row["speed_surface_m_s"], row["surface_altitude_m"],
                            row["mass_kg"], row["angle_of_attack_deg"]
                        )
                    )

                elapsed = time.perf_counter() - sample_clock
                time.sleep(max(0.0, INTERVAL_S - elapsed))

    except KeyboardInterrupt:
        print("\nЗапись остановлена пользователем.")
        print("CSV сохранён в папке проекта:", output_path)
        return 0
    except Exception as exc:
        print("ОШИБКА: {}: {}".format(type(exc).__name__, exc))
        return 1
    finally:
        if conn is not None:
            conn.close()

    return 0


if __name__ == "__main__":
    sys.exit(main())
