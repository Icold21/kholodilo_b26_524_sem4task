import threading
import time

INITIAL_BALANCE: int = 10_000
THREAD_COUNT: int = 20
WITHDRAW_AMOUNT: int = 1_000
REPEATS: int = 2


class BankAccount:
    def __init__(self, balance: int, use_lock: bool) -> None:
        self.balance: int = balance
        self.lock: threading.Lock = threading.Lock()
        self.use_lock: bool = use_lock
        self.success: int = 0
        self.rejected: int = 0
        self.stats_lock: threading.Lock = threading.Lock()

    def withdraw(self, amount: int) -> bool:
        if self.use_lock:
            with self.lock:
                return self.process_withdraw(amount)
        return self.process_withdraw(amount)

    def process_withdraw(self, amount: int) -> bool:
        if self.balance >= amount:
            time.sleep(0.002)
            self.balance -= amount
            with self.stats_lock:
                self.success += 1
            print(f"  Успешно снято {amount} руб., баланс: {self.balance} руб.")
            return True
        with self.stats_lock:
            self.rejected += 1
        print(
            f"  Отклонено снятие {amount} руб., недостаточно средств (баланс: {self.balance} руб.)"
        )
        return False


def run_experiment(use_lock: bool) -> tuple[BankAccount, float]:
    account = BankAccount(INITIAL_BALANCE, use_lock)
    start: float = time.perf_counter()
    threads: list[threading.Thread] = [
        threading.Thread(target=account.withdraw, args=(WITHDRAW_AMOUNT,))
        for _ in range(THREAD_COUNT)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return account, time.perf_counter() - start


def main() -> None:
    for title, use_lock in [("Без блокировки", False), ("С блокировкой Lock", True)]:
        for run_index in range(1, REPEATS + 1):
            print("=" * 70)
            print(f"{title}, запуск {run_index}")
            account, elapsed = run_experiment(use_lock)
            expected_balance: int = INITIAL_BALANCE - account.success * WITHDRAW_AMOUNT
            print(f"Начальный баланс: {INITIAL_BALANCE} руб.")
            print(f"Успешных операций: {account.success}")
            print(f"Отклонённых операций: {account.rejected}")
            print(f"Итоговый баланс: {account.balance} руб.")
            print(f"Ожидаемый баланс по числу успешных операций: {expected_balance} руб.")
            print(f"Баланс неотрицателен: {account.balance >= 0}")
            print(
                f"Баланс соответствует числу успешных операций: {account.balance == expected_balance}"
            )
            print(f"Время выполнения: {elapsed:.4f} с")


if __name__ == "__main__":
    main()
