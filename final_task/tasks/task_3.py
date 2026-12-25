import threading
import time

ITERATIONS: int = 100_000
THREAD_COUNT: int = 5
REPEATS: int = 3
counter: int = 0


def increment(use_delay: bool) -> None:
    global counter
    for _ in range(ITERATIONS):
        value: int = counter
        if use_delay:
            time.sleep(0)
        counter = value + 1


def run_experiment(use_delay: bool) -> tuple[int, float]:
    global counter
    counter = 0
    start: float = time.perf_counter()
    threads: list[threading.Thread] = [
        threading.Thread(target=increment, args=(use_delay,)) for _ in range(THREAD_COUNT)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    elapsed: float = time.perf_counter() - start
    return counter, elapsed


def main() -> None:
    expected: int = ITERATIONS * THREAD_COUNT
    print(f"Ожидаемое значение счётчика: {expected}")
    without_delay: list[tuple[int, float]] = [run_experiment(False) for _ in range(REPEATS)]
    print("Эксперименты без задержки:")
    for index, (value, elapsed) in enumerate(without_delay, start=1):
        print(f"  запуск {index}: counter={value}, время={elapsed:.4f} с")
    print(
        f"  среднее время: {sum(elapsed for _, elapsed in without_delay) / len(without_delay):.4f} "
        f"с"
    )

    with_delay: list[tuple[int, float]] = [run_experiment(True) for _ in range(REPEATS)]
    print("Эксперименты с задержкой time.sleep(0) между чтением и записью:")
    for index, (value, elapsed) in enumerate(with_delay, start=1):
        print(f"  запуск {index}: counter={value}, время={elapsed:.4f} с")
    print(f"  среднее время: {sum(elapsed for _, elapsed in with_delay) / len(with_delay):.4f} с")


if __name__ == "__main__":
    main()
