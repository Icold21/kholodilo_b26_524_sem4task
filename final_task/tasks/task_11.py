import concurrent.futures
import multiprocessing as mp
import sys
import time

sys.set_int_max_str_digits(0)

NUMBERS: list[int] = list(range(1000, 3000, 100))
REPEATS: int = 2
WORKERS: int = 4


def calculate_factorial(number: int) -> int:
    if number < 0:
        raise ValueError(f"Факториал не определён для отрицательного числа {number}")
    result: int = 1
    for value in range(2, number + 1):
        result *= value
    return result


def process_worker(number: int, result_queue: mp.Queue) -> None:
    try:
        result_queue.put((number, calculate_factorial(number), None))
    except Exception as exc:
        result_queue.put((number, None, repr(exc)))


def run_sequential() -> tuple[list[int], float]:
    start: float = time.perf_counter()
    results: list[int] = [calculate_factorial(number) for number in NUMBERS]
    return results, time.perf_counter() - start


def run_processes() -> tuple[list[int], float]:
    result_queue: mp.Queue = mp.Queue()
    processes: list[mp.Process] = [
        mp.Process(target=process_worker, args=(number, result_queue)) for number in NUMBERS
    ]
    start: float = time.perf_counter()
    for process in processes:
        process.start()
    received: list[tuple[int, int | None, str | None]] = [result_queue.get() for _ in NUMBERS]
    for process in processes:
        process.join()
    elapsed: float = time.perf_counter() - start
    result_queue.close()
    result_queue.join_thread()
    results_by_number: dict[int, int] = {}
    for number, value, error in received:
        if error is not None or value is None:
            raise RuntimeError(f"Ошибка для {number}: {error}")
        results_by_number[number] = value
    return [results_by_number[number] for number in NUMBERS], elapsed


def run_pool() -> tuple[list[int], float, str]:
    error_message: str = "исключений не было"
    start: float = time.perf_counter()
    with concurrent.futures.ProcessPoolExecutor(max_workers=WORKERS) as executor:
        futures: list[concurrent.futures.Future[int]] = [
            executor.submit(calculate_factorial, number) for number in NUMBERS
        ]
        results: list[int] = []
        for future in futures:
            try:
                results.append(future.result())
            except Exception as exc:
                print(f"  Перехвачено исключение в пуле: {exc!r}")
        bad_future: concurrent.futures.Future[int] = executor.submit(calculate_factorial, -1)
        try:
            bad_future.result()
        except ValueError as exc:
            error_message = str(exc)
            print(f"  Ожидаемо перехвачено исключение: {error_message}")
    return results, time.perf_counter() - start, error_message


def main() -> None:
    sequential_runs: list[tuple[list[int], float]] = [run_sequential() for _ in range(REPEATS)]
    process_runs: list[tuple[list[int], float]] = [run_processes() for _ in range(REPEATS)]
    pool_times: list[float] = []
    pool_results: list[int] = []
    error_message: str = ""
    for _ in range(REPEATS):
        pool_results, elapsed, error_message = run_pool()
        pool_times.append(elapsed)
    sequential_results: list[int] = sequential_runs[-1][0]
    process_results: list[int] = process_runs[-1][0]
    print("Результаты факториалов (число: количество цифр):")
    for number, result in zip(NUMBERS, sequential_results):
        print(f"  {number}: {len(str(result))} цифр")
    print(f"Совпадение всех вариантов: {sequential_results == process_results == pool_results}")
    sequential_time: float = sum(elapsed for _, elapsed in sequential_runs) / REPEATS
    process_time: float = sum(elapsed for _, elapsed in process_runs) / REPEATS
    pool_time: float = sum(pool_times) / REPEATS
    print(f"Последовательно: {sequential_time:.4f} с")
    print(f"Отдельный процесс на задачу: {process_time:.4f} с")
    print(f"ProcessPoolExecutor(max_workers=4): {pool_time:.4f} с")
    print(
        f"Накладные расходы отдельных процессов относительно пула: {process_time / pool_time:.2f}x"
    )
    print(f"Обработка исключения в пуле: {error_message}")


if __name__ == "__main__":
    main()
