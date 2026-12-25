import multiprocessing as mp
import time
from typing import Any

INITIAL_BALANCE: int = 100_000
PROCESS_COUNT: int = 10
OPERATIONS_PER_PROCESS: int = 100
WITHDRAW_AMOUNT: int = 100
DELAY: float = 0.001
REPEATS: int = 2


def worker(
    balance: Any,
    lock: Any,
    use_lock: bool,
    result_queue: mp.Queue,
) -> None:
    success: int = 0
    rejected: int = 0
    for _ in range(OPERATIONS_PER_PROCESS):
        if use_lock:
            with lock:
                if balance.value >= WITHDRAW_AMOUNT:
                    time.sleep(DELAY)
                    balance.value -= WITHDRAW_AMOUNT
                    success += 1
                else:
                    rejected += 1
        else:
            if balance.value >= WITHDRAW_AMOUNT:
                time.sleep(DELAY)
                balance.value -= WITHDRAW_AMOUNT
                success += 1
            else:
                rejected += 1
    result_queue.put((success, rejected))


def run_experiment(use_lock: bool) -> tuple[int, int, int, float]:
    balance = mp.Value("i", INITIAL_BALANCE)
    lock = mp.Lock()
    result_queue: mp.Queue = mp.Queue()
    processes: list[mp.Process] = [
        mp.Process(target=worker, args=(balance, lock, use_lock, result_queue))
        for _ in range(PROCESS_COUNT)
    ]
    start: float = time.perf_counter()
    for process in processes:
        process.start()
    results: list[tuple[int, int]] = [result_queue.get() for _ in processes]
    for process in processes:
        process.join()
    elapsed: float = time.perf_counter() - start
    result_queue.close()
    result_queue.join_thread()
    success: int = sum(item[0] for item in results)
    rejected: int = sum(item[1] for item in results)
    return success, rejected, int(balance.value), elapsed


def main() -> None:
    for title, use_lock in [
        ("С блокировкой multiprocessing.Lock", True),
        ("Без блокировки", False),
    ]:
        for run_index in range(1, REPEATS + 1):
            print("=" * 70)
            print(f"{title}, запуск {run_index}")
            success, rejected, final_balance, elapsed = run_experiment(use_lock)
            expected_balance: int = INITIAL_BALANCE - success * WITHDRAW_AMOUNT
            print(f"Начальный баланс: {INITIAL_BALANCE} руб.")
            print(f"Успешных операций: {success}")
            print(f"Отклонённых операций: {rejected}")
            print(f"Итоговый баланс: {final_balance} руб.")
            print(f"Ожидаемый баланс по числу успешных операций: {expected_balance} руб.")
            print(f"Баланс неотрицателен: {final_balance >= 0}")
            print(
                f"Баланс соответствует числу успешных операций: {final_balance == expected_balance}"
            )
            print(f"Время выполнения: {elapsed:.4f} с")


if __name__ == "__main__":
    main()
