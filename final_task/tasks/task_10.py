import multiprocessing as mp
import random
import time

SIZE: int = 10_000_000
CHUNK_COUNT: int = 4
REPEATS: int = 2


def process_chunk(data: list[int]) -> tuple[int, int, int]:
    return min(data), max(data), sum(data)


def worker(index: int, chunk: list[int], result_queue: mp.Queue) -> None:
    minimum, maximum, total = process_chunk(chunk)
    result_queue.put((index, minimum, maximum, total))


def combine_chunks(chunk_results: list[tuple[int, int, int]]) -> tuple[int, int, int]:
    minimum: int = min(item[0] for item in chunk_results)
    maximum: int = max(item[1] for item in chunk_results)
    total: int = sum(item[2] for item in chunk_results)
    return minimum, maximum, total


def run_sequential(chunks: list[list[int]]) -> tuple[tuple[int, int, int], float]:
    start: float = time.perf_counter()
    chunk_results: list[tuple[int, int, int]] = [process_chunk(chunk) for chunk in chunks]
    return combine_chunks(chunk_results), time.perf_counter() - start


def run_parallel(chunks: list[list[int]]) -> tuple[tuple[int, int, int], float]:
    result_queue: mp.Queue = mp.Queue()
    processes: list[mp.Process] = [
        mp.Process(target=worker, args=(index, chunk, result_queue))
        for index, chunk in enumerate(chunks)
    ]
    start: float = time.perf_counter()
    for process in processes:
        process.start()
    for process in processes:
        process.join()
    elapsed: float = time.perf_counter() - start
    received: list[tuple[int, int, int, int]] = [result_queue.get() for _ in chunks]
    result_queue.close()
    result_queue.join_thread()
    ordered: list[tuple[int, int, int]] = [
        (minimum, maximum, total) for _, minimum, maximum, total in sorted(received)
    ]
    return combine_chunks(ordered), elapsed


def main() -> None:
    random.seed(42)
    print("Генерирую массив из 10 000 000 случайных целых чисел...")
    data: list[int] = [random.randint(-1_000_000, 1_000_000) for _ in range(SIZE)]
    chunk_size: int = SIZE // CHUNK_COUNT
    chunks: list[list[int]] = [
        data[index * chunk_size : (index + 1) * chunk_size] for index in range(CHUNK_COUNT)
    ]
    sequential_runs: list[tuple[tuple[int, int, int], float]] = [
        run_sequential(chunks) for _ in range(REPEATS)
    ]
    parallel_runs: list[tuple[tuple[int, int, int], float]] = [
        run_parallel(chunks) for _ in range(REPEATS)
    ]
    sequential_result: tuple[int, int, int] = sequential_runs[-1][0]
    parallel_result: tuple[int, int, int] = parallel_runs[-1][0]
    sequential_time: float = sum(elapsed for _, elapsed in sequential_runs) / REPEATS
    parallel_time: float = sum(elapsed for _, elapsed in parallel_runs) / REPEATS
    print(
        f"Последовательный результат: min={sequential_result[0]}, max={sequential_result[1]}, "
        f"sum={sequential_result[2]}"
    )
    print(
        f"Параллельный результат: min={parallel_result[0]}, max={parallel_result[1]}, "
        f"sum={parallel_result[2]}"
    )
    print(f"Результаты совпадают: {sequential_result == parallel_result}")
    print(f"Среднее время последовательной обработки: {sequential_time:.4f} с")
    print(f"Среднее время параллельной обработки: {parallel_time:.4f} с")
    print(f"Ускорение: {sequential_time / parallel_time:.2f}x")


if __name__ == "__main__":
    main()
