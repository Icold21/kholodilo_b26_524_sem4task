import multiprocessing as mp
import time

NUMBERS: list[int] = [200_000, 250_000, 300_000, 350_000]
REPEATS: int = 3


def calculate(number: int) -> int:
    total: int = 0
    for value in range(1, number + 1):
        total += value * value
    return total


def worker(number: int, result_queue: mp.Queue) -> None:
    result_queue.put((number, calculate(number)))


def run_sequential() -> tuple[list[tuple[int, int]], float]:
    start: float = time.perf_counter()
    results: list[tuple[int, int]] = [(number, calculate(number)) for number in NUMBERS]
    return results, time.perf_counter() - start


def run_parallel() -> tuple[list[tuple[int, int]], float]:
    result_queue: mp.Queue = mp.Queue()
    processes: list[mp.Process] = [
        mp.Process(target=worker, args=(number, result_queue)) for number in NUMBERS
    ]
    start: float = time.perf_counter()
    for process in processes:
        process.start()
    for process in processes:
        process.join()
    elapsed: float = time.perf_counter() - start
    results: list[tuple[int, int]] = [result_queue.get() for _ in NUMBERS]
    result_queue.close()
    result_queue.join_thread()
    return sorted(results), elapsed


def main() -> None:
    sequential_runs: list[tuple[list[tuple[int, int]], float]] = [
        run_sequential() for _ in range(REPEATS)
    ]
    parallel_runs: list[tuple[list[tuple[int, int]], float]] = [
        run_parallel() for _ in range(REPEATS)
    ]
    sequential_results: list[tuple[int, int]] = sequential_runs[-1][0]
    parallel_results: list[tuple[int, int]] = parallel_runs[-1][0]
    sequential_times: list[float] = [elapsed for _, elapsed in sequential_runs]
    parallel_times: list[float] = [elapsed for _, elapsed in parallel_runs]
    print("Результаты: сумма квадратов чисел от 1 до number")
    for number, value in sequential_results:
        print(f"  number={number}: {value}")
    print(f"Совпадение результатов: {sequential_results == parallel_results}")
    print(f"Среднее последовательное время: {sum(sequential_times) / len(sequential_times):.4f} с")
    print(f"Среднее параллельное время: {sum(parallel_times) / len(parallel_times):.4f} с")
    speedup: float = (sum(sequential_times) / len(sequential_times)) / (
        sum(parallel_times) / len(parallel_times)
    )
    print(f"Ускорение: {speedup:.2f}x")


if __name__ == "__main__":
    main()
