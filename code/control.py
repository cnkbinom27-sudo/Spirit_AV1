from enum import Enum


class Phase(Enum):

    ROLL = "Разбег"
    CLIMB = "Набор высоты"
    CRUISE = "Горизонтальный полёт"
    DESCENT = "Снижение"
    ROLLOUT = "Посадочный пробег"
    STOP = "Остановка"


PHASES = list(Phase)


def next_phase(phase):

    index = PHASES.index(phase)

    if index == len(PHASES) - 1:
        return Phase.STOP

    return PHASES[index + 1]


if __name__ == "__main__":

    print("SPIRIT AV-1 — проверка фаз полёта")
    print("=" * 50)

    phase = Phase.ROLL

    while phase != Phase.STOP:

        print(phase.value)

        phase = next_phase(phase)

    print(phase.value)

    print("=" * 50)
    print("Проверка последовательности завершена!")