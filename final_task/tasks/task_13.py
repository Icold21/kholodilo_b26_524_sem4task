import multiprocessing as mp
import random
import time
from multiprocessing.connection import Connection

COUNT: int = 100
REPEATS: int = 3


def pipe_worker(conn: Connection) -> None:
    data: list[float] = conn.recv()
    result: dict[str, float] = {
        "sum": sum(data),
        "mean": sum(data) / len(data),
        "min": min(data),
        "max": max(data),
    }
    conn.send(result)
    conn.close()


def queue_worker(request_queue: mp.Queue, response_queue: mp.Queue) -> None:
    data: list[float] = request_queue.get()
    result: dict[str, float] = {
        "sum": sum(data),
        "mean": sum(data) / len(data),
        "min": min(data),
        "max": max(data),
    }
    response_queue.put(result)
    request_queue.close()
    response_queue.close()


def run_pipe(data: list[float]) -> tuple[dict[str, float], float]:
    parent_conn, child_conn = mp.Pipe()
    process: mp.Process = mp.Process(target=pipe_worker, args=(child_conn,))
    start: float = time.perf_counter()
    process.start()
    child_conn.close()
    parent_conn.send(data)
    result: dict[str, float] = parent_conn.recv()
    parent_conn.close()
    process.join()
    return result, time.perf_counter() - start


def run_queue(data: list[float]) -> tuple[dict[str, float], float]:
    request_queue: mp.Queue = mp.Queue()
    response_queue: mp.Queue = mp.Queue()
    process: mp.Process = mp.Process(target=queue_worker, args=(request_queue, response_queue))
    start: float = time.perf_counter()
    process.start()
    request_queue.put(data)
    result: dict[str, float] = response_queue.get()
    process.join()
    request_queue.close()
    response_queue.close()
    request_queue.join_thread()
    response_queue.join_thread()
    return result, time.perf_counter() - start


def main() -> None:
    random.seed(42)
    data: list[float] = [random.uniform(-100.0, 100.0) for _ in range(COUNT)]
    expected: dict[str, float] = {
        "sum": sum(data),
        "mean": sum(data) / len(data),
        "min": min(data),
        "max": max(data),
    }
    pipe_times: list[float] = []
    queue_times: list[float] = []
    pipe_result: dict[str, float] = {}
    queue_result: dict[str, float] = {}
    for _ in range(REPEATS):
        pipe_result, pipe_elapsed = run_pipe(data)
        queue_result, queue_elapsed = run_queue(data)
        pipe_times.append(pipe_elapsed)
        queue_times.append(queue_elapsed)
    print("Результаты через Pipe:")
    for key, value in pipe_result.items():
        print(f"  {key}: {value:.4f}")
    print("Результаты через Queue:")
    for key, value in queue_result.items():
        print(f"  {key}: {value:.4f}")
    print(
        f"Pipe совпал с ожиданием: {all(abs(pipe_result[key] - expected[key]) < 1e-9 for key in expected)}"
    )
    print(
        f"Queue совпал с ожиданием: {all(abs(queue_result[key] - expected[key]) < 1e-9 for key in expected)}"
    )
    print(f"Среднее время Pipe: {sum(pipe_times) / len(pipe_times):.4f} с")
    print(f"Среднее время Queue: {sum(queue_times) / len(queue_times):.4f} с")


if __name__ == "__main__":
    main()
