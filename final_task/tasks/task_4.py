import threading
import time

ITERATIONS: int = 100_000
THREAD_COUNT: int = 5
REPEATS: int = 3
counter: int = 0
lock: threading.Lock = threading.Lock()


def increment_unsafe(use_delay: bool) -> None:
    global counter
    for _ in range(ITERATIONS):
        value: int = counter
        if use_delay:
            time.sleep(0)
        counter = value + 1


def increment_locked(use_delay: bool) -> None:
    global counter
    for _ in range(ITERATIONS):
        with lock:
            value: int = counter
            if use_delay:
                time.sleep(0)
            counter = value + 1


def run_experiment(use_lock: bool, use_delay: bool) -> tuple[int, float]:
    global counter
    counter = 0
    target = increment_locked if use_lock else increment_unsafe
    start: float = time.perf_counter()
    threads: list[threading.Thread] = [
        threading.Thread(target=target, args=(use_delay,)) for _ in range(THREAD_COUNT)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    elapsed: float = time.perf_counter() - start
    return counter, elapsed


def main() -> None:
    expected: int = ITERATIONS * THREAD_COUNT
    print(f"Ожидаемое значение: {expected}")
    variants = [
        ("Без блокировки, с задержкой", False, True),
        ("С блокировкой, с задержкой", True, True),
        ("Без блокировки, без задержки", False, False),
        ("С блокировкой, без задержки", True, False),
    ]
    for title, use_lock, use_delay in variants:
        results: list[tuple[int, float]] = [
            run_experiment(use_lock, use_delay) for _ in range(REPEATS)
        ]
        values: list[int] = [value for value, _ in results]
        times: list[float] = [elapsed for _, elapsed in results]
        print("=" * 70)
        print(title)
        print(f"  значения counter: {values}")
        print(f"  среднее время: {sum(times) / len(times):.4f} с")
        print(f"  корректность: {all(value == expected for value in values)}")


if __name__ == "__main__":
    main()
