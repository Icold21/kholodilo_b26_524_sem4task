import asyncio
import concurrent.futures
import threading
import time

TASK_COUNT: int = 10
WAIT_SECONDS: float = 2.0
REPEATS: int = 2


def timed_task(task_id: int, records: list[tuple[int, float, float]], start_ref: float) -> str:
    start: float = time.perf_counter() - start_ref
    print(f"  Задача {task_id}: начало")
    time.sleep(WAIT_SECONDS)
    end: float = time.perf_counter() - start_ref
    records.append((task_id, start, end))
    print(f"  Задача {task_id}: завершение")
    return f"задача_{task_id}_выполнена"


def run_sequential() -> tuple[list[str], list[tuple[int, float, float]], float]:
    records: list[tuple[int, float, float]] = []
    start_ref: float = time.perf_counter()
    results: list[str] = [
        timed_task(task_id, records, start_ref) for task_id in range(1, TASK_COUNT + 1)
    ]
    return results, records, time.perf_counter() - start_ref


def run_threads() -> tuple[list[str], list[tuple[int, float, float]], float]:
    records: list[tuple[int, float, float]] = []
    results: dict[int, str] = {}
    start_ref: float = time.perf_counter()

    def worker(task_id: int) -> None:
        results[task_id] = timed_task(task_id, records, start_ref)

    threads: list[threading.Thread] = [
        threading.Thread(target=worker, args=(task_id,)) for task_id in range(1, TASK_COUNT + 1)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return (
        [results[task_id] for task_id in sorted(results)],
        records,
        time.perf_counter() - start_ref,
    )


def run_pool() -> tuple[list[str], list[tuple[int, float, float]], float]:
    records: list[tuple[int, float, float]] = []
    start_ref: float = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=TASK_COUNT) as executor:
        futures: list[concurrent.futures.Future[str]] = [
            executor.submit(timed_task, task_id, records, start_ref)
            for task_id in range(1, TASK_COUNT + 1)
        ]
        results: list[str] = [future.result() for future in futures]
    return results, records, time.perf_counter() - start_ref


async def async_timed_task(
    task_id: int, records: list[tuple[int, float, float]], start_ref: float
) -> str:
    start: float = time.perf_counter() - start_ref
    print(f"  Задача {task_id}: начало")
    await asyncio.sleep(WAIT_SECONDS)
    end: float = time.perf_counter() - start_ref
    records.append((task_id, start, end))
    print(f"  Задача {task_id}: завершение")
    return f"задача_{task_id}_выполнена"


async def run_async() -> tuple[list[str], list[tuple[int, float, float]], float]:
    records: list[tuple[int, float, float]] = []
    start_ref: float = time.perf_counter()
    results: list[str] = list(
        await asyncio.gather(
            *(async_timed_task(task_id, records, start_ref) for task_id in range(1, TASK_COUNT + 1))
        )
    )
    return results, records, time.perf_counter() - start_ref


def print_diagram(records: list[tuple[int, float, float]], total: float, width: int = 60) -> None:
    print("Временная диаграмма:")
    for task_id, start, end in sorted(records):
        left: int = int(round(start / total * width))
        right: int = max(left + 1, int(round(end / total * width)))
        line: str = " " * left + "[" + "=" * max(0, right - left - 1) + "]"
        print(f"task_{task_id:02d}: {line:<{width + 2}} {start:.2f} - {end:.2f}")


def main() -> None:
    variants = [
        ("Последовательно", run_sequential),
        ("threading", run_threads),
        ("ThreadPoolExecutor", run_pool),
    ]
    summary: dict[str, float] = {}
    expected_results: list[str] = [
        f"задача_{task_id}_выполнена" for task_id in range(1, TASK_COUNT + 1)
    ]
    for title, runner in variants:
        times: list[float] = []
        last_results: list[str] = []
        last_records: list[tuple[int, float, float]] = []
        for run_index in range(1, REPEATS + 1):
            print("=" * 70)
            print(f"{title}, запуск {run_index}")
            results, records, elapsed = runner()
            times.append(elapsed)
            last_results = results
            last_records = records
            print(
                f"Получено результатов: {len(results)}; корректность: {sorted(results) == sorted(expected_results)}; "
                f"время: {elapsed:.2f} с"
            )
        average: float = sum(times) / len(times)
        summary[title] = average
        print_diagram(last_records, times[-1])
        print(f"Среднее время ({title}): {average:.2f} с")

    async_times: list[float] = []
    last_async_results: list[str] = []
    last_async_records: list[tuple[int, float, float]] = []
    for run_index in range(1, REPEATS + 1):
        print("=" * 70)
        print(f"asyncio, запуск {run_index}")
        results, records, elapsed = asyncio.run(run_async())
        async_times.append(elapsed)
        last_async_results = results
        last_async_records = records
        print(
            f"Получено результатов: {len(results)}; корректность: {sorted(results) == sorted(expected_results)}; "
            f"время: {elapsed:.2f} с"
        )
    average_async: float = sum(async_times) / len(async_times)
    summary["asyncio"] = average_async
    print_diagram(last_async_records, async_times[-1])
    print(f"Среднее время (asyncio): {average_async:.2f} с")

    print("=" * 70)
    print("| Способ выполнения  | Общее время |")
    print("| ------------------ | ----------- |")
    for title in ["Последовательно", "threading", "ThreadPoolExecutor", "asyncio"]:
        print(f"| {title:<18} | {summary[title]:>9.2f} с |")


if __name__ == "__main__":
    main()
