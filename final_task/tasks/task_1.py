import threading
import time

REPEATS: int = 2


def task_a(events: list[tuple[str, str, float]], start_ref: float) -> None:
    start: float = time.perf_counter() - start_ref
    events.append(("task_a", "START", start))
    print(f"[{start:5.2f}] task_a: начало")
    time.sleep(3.0)
    end: float = time.perf_counter() - start_ref
    events.append(("task_a", "END", end))
    print(f"[{end:5.2f}] task_a: завершение")


def task_b(events: list[tuple[str, str, float]], start_ref: float) -> None:
    start: float = time.perf_counter() - start_ref
    events.append(("task_b", "START", start))
    print(f"[{start:5.2f}] task_b: начало")
    time.sleep(5.0)
    end: float = time.perf_counter() - start_ref
    events.append(("task_b", "END", end))
    print(f"[{end:5.2f}] task_b: завершение")


def print_table(events: list[tuple[str, str, float]]) -> None:
    print("Время | task_a | task_b")
    print("------+--------+--------")
    rows: dict[float, dict[str, str]] = {}
    for name, kind, moment in events:
        rows.setdefault(round(moment, 1), {})[name] = kind
    for moment in sorted(rows):
        row: dict[str, str] = rows[moment]
        print(f"{moment:5.1f} | {row.get('task_a', ''):6s} | {row.get('task_b', '')}")


def print_diagram(events: list[tuple[str, str, float]], total: float, width: int = 50) -> None:
    print("Диаграмма:")
    for name in ("task_a", "task_b"):
        start: float = next(
            moment for task_name, kind, moment in events if task_name == name and kind == "START"
        )
        end: float = next(
            moment for task_name, kind, moment in events if task_name == name and kind == "END"
        )
        left: int = int(round(start / total * width))
        right: int = max(left + 2, int(round(end / total * width)))
        line: str = " " * left + "[" + "=" * max(1, right - left - 1) + "]"
        print(f"{name}: {line:<{width + 2}} {start:.1f} - {end:.1f}")


def run_sequential() -> tuple[list[tuple[str, str, float]], float]:
    events: list[tuple[str, str, float]] = []
    start_ref: float = time.perf_counter()
    task_a(events, start_ref)
    task_b(events, start_ref)
    total: float = time.perf_counter() - start_ref
    return events, total


def run_threaded() -> tuple[list[tuple[str, str, float]], float]:
    events: list[tuple[str, str, float]] = []
    start_ref: float = time.perf_counter()
    first = threading.Thread(target=task_a, args=(events, start_ref))
    second = threading.Thread(target=task_b, args=(events, start_ref))
    first.start()
    second.start()
    first.join()
    second.join()
    total: float = time.perf_counter() - start_ref
    return events, total


def main() -> None:
    sequential_times: list[float] = []
    sequential_events: list[tuple[str, str, float]] = []
    for _ in range(REPEATS):
        sequential_events, total = run_sequential()
        sequential_times.append(total)
        print(f"Последовательный запуск, итерация: {total:.2f} с")
    print("Последовательное выполнение:")
    print_table(sequential_events)
    print_diagram(sequential_events, sequential_times[-1])
    print(f"Среднее общее время: {sum(sequential_times) / len(sequential_times):.2f} сек.")

    threaded_times: list[float] = []
    threaded_events: list[tuple[str, str, float]] = []
    for _ in range(REPEATS):
        threaded_events, total = run_threaded()
        threaded_times.append(total)
        print(f"Конкурентный запуск, итерация: {total:.2f} с")
    print("Конкурентное выполнение:")
    print_table(threaded_events)
    print_diagram(threaded_events, threaded_times[-1])
    print(f"Среднее общее время: {sum(threaded_times) / len(threaded_times):.2f} сек.")


if __name__ == "__main__":
    main()
