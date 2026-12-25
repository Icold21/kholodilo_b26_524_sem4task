import asyncio
import time

REPEATS: int = 2


async def worker_a(
    blocking: bool,
    events: list[tuple[str, str, float]],
    start_ref: float,
) -> str:
    start: float = time.perf_counter() - start_ref
    events.append(("worker_a", "START", start))
    print(f"[{start:5.2f}] worker_a: начало")
    if blocking:
        time.sleep(3.0)
    else:
        await asyncio.sleep(3.0)
    end: float = time.perf_counter() - start_ref
    events.append(("worker_a", "END", end))
    print(f"[{end:5.2f}] worker_a: завершение")
    return "worker_a готов"


async def worker_b(
    blocking: bool,
    events: list[tuple[str, str, float]],
    start_ref: float,
) -> str:
    start: float = time.perf_counter() - start_ref
    events.append(("worker_b", "START", start))
    print(f"[{start:5.2f}] worker_b: начало")
    if blocking:
        time.sleep(3.0)
    else:
        await asyncio.sleep(3.0)
    end: float = time.perf_counter() - start_ref
    events.append(("worker_b", "END", end))
    print(f"[{end:5.2f}] worker_b: завершение")
    return "worker_b готов"


async def run_experiment(blocking: bool) -> tuple[list[tuple[str, str, float]], list[str], float]:
    events: list[tuple[str, str, float]] = []
    start_ref: float = time.perf_counter()
    results: list[str] = list(
        await asyncio.gather(
            worker_a(blocking, events, start_ref),
            worker_b(blocking, events, start_ref),
        )
    )
    total: float = time.perf_counter() - start_ref
    return events, results, total


def print_schedule(events: list[tuple[str, str, float]]) -> None:
    print("Хронология событий:")
    for name, kind, moment in sorted(events, key=lambda item: item[2]):
        print(f"  {moment:5.2f} с: {name} {kind}")


def main() -> None:
    for title, blocking in [
        ("Эксперимент 1: time.sleep(3) внутри async-функции", True),
        ("Эксперимент 2: await asyncio.sleep(3)", False),
    ]:
        times: list[float] = []
        last_events: list[tuple[str, str, float]] = []
        last_results: list[str] = []
        for run_index in range(1, REPEATS + 1):
            print("=" * 70)
            print(f"{title}, запуск {run_index}")
            events, results, total = asyncio.run(run_experiment(blocking))
            times.append(total)
            last_events = events
            last_results = results
            print_schedule(events)
            print(f"Результаты: {results}; время: {total:.2f} с")
        print(f"Среднее время: {sum(times) / len(times):.2f} с")


if __name__ == "__main__":
    main()
