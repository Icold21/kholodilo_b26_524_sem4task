import concurrent.futures
import threading
import time

REPEATS: int = 2
FILE_COUNT: int = 10


class ConcurrencyTracker:
    def __init__(self) -> None:
        self.lock: threading.Lock = threading.Lock()
        self.active: int = 0
        self.max_active: int = 0

    def enter(self) -> None:
        with self.lock:
            self.active += 1
            self.max_active = max(self.max_active, self.active)

    def leave(self) -> None:
        with self.lock:
            self.active -= 1


def download_file(file_number: int, tracker: ConcurrencyTracker) -> tuple[str, float]:
    duration: float = 0.3 + 0.1 * (file_number % 5)
    filename: str = f"file_{file_number}.dat"
    print(f"Файл {file_number}: начало загрузки ({filename})")
    start: float = time.perf_counter()
    tracker.enter()
    time.sleep(duration)
    tracker.leave()
    elapsed: float = time.perf_counter() - start
    print(f"Файл {file_number}: загрузка завершена за {elapsed:.2f} с")
    return filename, elapsed


def run_sequential() -> tuple[list[tuple[str, float]], float, int]:
    tracker = ConcurrencyTracker()
    start: float = time.perf_counter()
    results: list[tuple[str, float]] = [
        download_file(number, tracker) for number in range(1, FILE_COUNT + 1)
    ]
    return results, time.perf_counter() - start, tracker.max_active


def run_threads() -> tuple[list[tuple[str, float]], float, int]:
    tracker = ConcurrencyTracker()
    results: dict[int, tuple[str, float]] = {}
    start: float = time.perf_counter()

    def worker(number: int) -> None:
        results[number] = download_file(number, tracker)

    threads: list[threading.Thread] = [
        threading.Thread(target=worker, args=(number,)) for number in range(1, FILE_COUNT + 1)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return (
        [results[number] for number in sorted(results)],
        time.perf_counter() - start,
        tracker.max_active,
    )


def run_pool() -> tuple[list[tuple[str, float]], float, int]:
    tracker = ConcurrencyTracker()
    start: float = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures: list[concurrent.futures.Future[tuple[str, float]]] = [
            executor.submit(download_file, number, tracker) for number in range(1, FILE_COUNT + 1)
        ]
        results: list[tuple[str, float]] = [future.result() for future in futures]
    return results, time.perf_counter() - start, tracker.max_active


def main() -> None:
    variants = [
        ("Последовательная загрузка", run_sequential),
        ("Загрузка через threading.Thread", run_threads),
        ("Загрузка через ThreadPoolExecutor(max_workers=3)", run_pool),
    ]
    for title, runner in variants:
        times: list[float] = []
        last_results: list[tuple[str, float]] = []
        last_max: int = 0
        for _ in range(REPEATS):
            results, elapsed, max_active = runner()
            times.append(elapsed)
            last_results = results
            last_max = max_active
        print("=" * 70)
        print(title)
        for filename, duration in sorted(last_results):
            print(f"  {filename}: {duration:.2f} с")
        print(f"Максимум одновременных загрузок: {last_max}")
        print(f"Среднее общее время из {REPEATS} запусков: {sum(times) / len(times):.2f} с")


if __name__ == "__main__":
    main()
