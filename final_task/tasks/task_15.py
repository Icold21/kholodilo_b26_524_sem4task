import asyncio
import time

REPEATS: int = 2


async def task_a(events: list[tuple[str, str, float]], start_ref: float) -> None:
    start: float = time.perf_counter() - start_ref
    events.append(("task_a", "START", start))
    print(f"[{start:5.2f}] task_a: начало")
    await asyncio.sleep(3.0)
    end: float = time.perf_counter() - start_ref
    events.append(("task_a", "END", end))
    print(f"[{end:5.2f}] task_a: завершение")


async def task_b(events: list[tuple[str, str, float]], start_ref: float) -> None:
    start: float = time.perf_counter() - start_ref
    events.append(("task_b", "START", start))
    print(f"[{start:5.2f}] task_b: начало")
    await asyncio.sleep(5.0)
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


async def run_sequential() -> tuple[list[tuple[str, str, float]], float]:
    events: list[tuple[str, str, float]] = []
    start_ref: float = time.perf_counter()
    await task_a(events, start_ref)
    await task_b(events, start_ref)
    total: float = time.perf_counter() - start_ref
    return events, total


async def run_concurrent() -> tuple[list[tuple[str, str, float]], float]:
    events: list[tuple[str, str, float]] = []
    start_ref: float = time.perf_counter()
    await asyncio.gather(task_a(events, start_ref), task_b(events, start_ref))
    total: float = time.perf_counter() - start_ref
    return events, total


def main() -> None:
    sequential_times: list[float] = []
    sequential_events: list[tuple[str, str, float]] = []
    for _ in range(REPEATS):
        sequential_events, total = asyncio.run(run_sequential())
        sequential_times.append(total)
        print(f"Последовательный asyncio, итерация: {total:.2f} с")
    print("Последовательный запуск корутин:")
    print_table(sequential_events)
    print_diagram(sequential_events, sequential_times[-1])
    print(f"Среднее общее время: {sum(sequential_times) / len(sequential_times):.2f} сек.")

    concurrent_times: list[float] = []
    concurrent_events: list[tuple[str, str, float]] = []
    for _ in range(REPEATS):
        concurrent_events, total = asyncio.run(run_concurrent())
        concurrent_times.append(total)
        print(f"Конкурентный asyncio, итерация: {total:.2f} с")
    print("Конкурентный запуск корутин:")
    print_table(concurrent_events)
    print_diagram(concurrent_events, concurrent_times[-1])
    print(f"Среднее общее время: {sum(concurrent_times) / len(concurrent_times):.2f} сек.")


if __name__ == "__main__":
    main()
