import asyncio
import multiprocessing as mp
import threading
import time

TASKS: list[tuple[int, int]] = [(20_000, 150), (25_000, 150), (30_000, 150), (35_000, 150)]
REPEATS: int = 3


def calculate(number: int, repeats: int) -> int:
    total: int = 0
    for _ in range(repeats):
        for value in range(1, number + 1):
            total += value * value + value * value * value
    return total


def expected_result(number: int, repeats: int) -> int:
    sum_squares: int = number * (number + 1) * (2 * number + 1) // 6
    sum_cubes: int = (number * (number + 1) // 2) ** 2
    return repeats * (sum_squares + sum_cubes)


def mp_worker(index: int, number: int, repeats: int, result_queue: mp.Queue) -> None:
    result_queue.put((index, calculate(number, repeats)))


def run_sequential() -> tuple[list[int], float]:
    start: float = time.perf_counter()
    results: list[int] = [calculate(number, repeats) for number, repeats in TASKS]
    return results, time.perf_counter() - start


def run_threading() -> tuple[list[int], float]:
    results: list[int] = [0] * len(TASKS)

    def worker(index: int, number: int, repeats: int) -> None:
        results[index] = calculate(number, repeats)

    start: float = time.perf_counter()
    threads: list[threading.Thread] = [
        threading.Thread(target=worker, args=(index, number, repeats))
        for index, (number, repeats) in enumerate(TASKS)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return results, time.perf_counter() - start


def run_multiprocessing() -> tuple[list[int], float]:
    result_queue: mp.Queue = mp.Queue()
    processes: list[mp.Process] = [
        mp.Process(target=mp_worker, args=(index, number, repeats, result_queue))
        for index, (number, repeats) in enumerate(TASKS)
    ]
    start: float = time.perf_counter()
    for process in processes:
        process.start()
    received: list[tuple[int, int]] = [result_queue.get() for _ in TASKS]
    for process in processes:
        process.join()
    elapsed: float = time.perf_counter() - start
    result_queue.close()
    result_queue.join_thread()
    return [value for _, value in sorted(received)], elapsed


async def async_calculate(number: int, repeats: int) -> int:
    return calculate(number, repeats)


async def run_async() -> tuple[list[int], float]:
    start: float = time.perf_counter()
    results: list[int] = list(
        await asyncio.gather(*(async_calculate(number, repeats) for number, repeats in TASKS))
    )
    return results, time.perf_counter() - start


def main() -> None:
    reference: list[int] = [expected_result(number, repeats) for number, repeats in TASKS]
    variant_runners = [
        ("Последовательно", run_sequential),
        ("threading", run_threading),
        ("multiprocessing", run_multiprocessing),
    ]
    summary: dict[str, float] = {}
    for title, runner in variant_runners:
        times: list[float] = []
        last_results: list[int] = []
        for _ in range(REPEATS):
            results, elapsed = runner()
            times.append(elapsed)
            last_results = results
        average: float = sum(times) / len(times)
        summary[title] = average
        print(
            f"{title}: результаты корректны={last_results == reference}, среднее время={average:.4f} "
            f"с"
        )
    async_times: list[float] = []
    async_results: list[int] = []
    for _ in range(REPEATS):
        async_results, elapsed = asyncio.run(run_async())
        async_times.append(elapsed)
    average_async: float = sum(async_times) / len(async_times)
    summary["asyncio"] = average_async
    print(
        f"asyncio: результаты корректны={async_results == reference}, среднее время={average_async:.4f} "
        f"с"
    )
    print("Полученные результаты:")
    for (number, repeats), value in zip(TASKS, reference):
        print(f"  number={number}, repeats={repeats}: {value}")
    print("Сравнение производительности:")
    baseline: float = summary["Последовательно"]
    for title in ["Последовательно", "threading", "multiprocessing", "asyncio"]:
        print(
            f"  {title:<16}: {summary[title]:.4f} с, ускорение относительно последовательного: "
            f"{baseline / summary[title]:.2f}x"
        )


if __name__ == "__main__":
    main()
