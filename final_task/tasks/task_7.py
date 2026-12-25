import threading
import time

INITIAL_BALANCE: int = 10_000
REPEATS: int = 3


class BankAccount:
    def __init__(self, balance: int, use_rlock: bool) -> None:
        self.balance: int = balance
        self.use_rlock: bool = use_rlock
        self.lock: threading.RLock | threading.Lock = (
            threading.RLock() if use_rlock else threading.Lock()
        )

    def get_balance(self) -> int:
        with self.lock:
            return self.balance

    def withdraw(self, amount: int) -> bool:
        with self.lock:
            if self.balance >= amount:
                time.sleep(0.001)
                self.balance -= amount
                return True
            return False

    def withdraw_with_report(self, amount: int) -> tuple[bool, int]:
        with self.lock:
            success: bool = self.withdraw(amount)
            balance: int = self.get_balance()
            print(f"  Отчёт: снятие {amount} руб. успешно={success}, баланс={balance} руб.")
            return success, balance


def run_rlock_experiment() -> tuple[BankAccount, list[tuple[bool, int]], float]:
    account = BankAccount(INITIAL_BALANCE, True)
    reports: list[tuple[bool, int]] = []
    reports_lock: threading.Lock = threading.Lock()

    def worker() -> None:
        for _ in range(10):
            report = account.withdraw_with_report(100)
            with reports_lock:
                reports.append(report)

    threads: list[threading.Thread] = [threading.Thread(target=worker) for _ in range(5)]
    start: float = time.perf_counter()
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return account, reports, time.perf_counter() - start


def main() -> None:
    times: list[float] = []
    account = BankAccount(INITIAL_BALANCE, True)
    for index in range(1, REPEATS + 1):
        account, reports, elapsed = run_rlock_experiment()
        times.append(elapsed)
        successful: int = sum(1 for success, _ in reports if success)
        rejected: int = len(reports) - successful
        print(
            f"RLock, запуск {index}: успешно={successful}, отклонено={rejected}, итоговый "
            f"баланс={account.get_balance()} руб., время={elapsed:.4f} с"
        )
    print(f"Среднее время RLock-эксперимента: {sum(times) / len(times):.4f} с")

    deadlock_account = BankAccount(INITIAL_BALANCE, False)
    holder = threading.Thread(
        target=deadlock_account.withdraw_with_report, args=(100,), daemon=True
    )
    holder.start()
    holder.join(timeout=1.0)
    if holder.is_alive():
        print(
            "С обычным Lock: поток завис внутри withdraw_with_report - обнаружена взаимная "
            "блокировка."
        )
    else:
        print("С обычным Lock: операция завершилась без взаимной блокировки.")


if __name__ == "__main__":
    main()
