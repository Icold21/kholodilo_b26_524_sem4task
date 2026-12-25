import threading
import time

INITIAL_BALANCE: int = 5_000
REPEATS: int = 2


class BankAccount:
    def __init__(self, balance: int, thread_safe: bool) -> None:
        self.initial_balance: int = balance
        self.balance: int = balance
        self.thread_safe: bool = thread_safe
        self.lock: threading.Lock = threading.Lock()
        self.journal: list[tuple[str, int, bool, int]] = []

    def deposit(self, amount: int) -> bool:
        if self.thread_safe:
            with self.lock:
                return self.deposit_impl(amount)
        return self.deposit_impl(amount)

    def deposit_impl(self, amount: int) -> bool:
        if not self.thread_safe:
            time.sleep(0.002)
        self.balance += amount
        self.journal.append(("deposit", amount, True, self.balance))
        print(f"  Пополнение +{amount} руб., баланс: {self.balance} руб.")
        return True

    def withdraw(self, amount: int) -> bool:
        if self.thread_safe:
            with self.lock:
                return self.withdraw_impl(amount)
        return self.withdraw_impl(amount)

    def withdraw_impl(self, amount: int) -> bool:
        if self.balance >= amount:
            if not self.thread_safe:
                time.sleep(0.002)
            self.balance -= amount
            self.journal.append(("withdraw", amount, True, self.balance))
            print(f"  Снятие -{amount} руб., баланс: {self.balance} руб.")
            return True
        self.journal.append(("withdraw", amount, False, self.balance))
        print(f"  Отказ в снятии {amount} руб., баланс: {self.balance} руб.")
        return False


def run_experiment(thread_safe: bool) -> tuple[BankAccount, float]:
    account = BankAccount(INITIAL_BALANCE, thread_safe)
    start: float = time.perf_counter()
    threads: list[threading.Thread] = []
    for _ in range(5):
        threads.append(threading.Thread(target=account.deposit, args=(500,)))
    for _ in range(10):
        threads.append(threading.Thread(target=account.withdraw, args=(700,)))
    for _ in range(5):
        threads.append(threading.Thread(target=account.withdraw, args=(300,)))
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return account, time.perf_counter() - start


def journal_net(account: BankAccount) -> int:
    net: int = 0
    for operation, amount, success, _ in account.journal:
        if success:
            net += amount if operation == "deposit" else -amount
    return net


def main() -> None:
    for title, thread_safe in [("Без блокировок", False), ("С блокировкой Lock", True)]:
        for run_index in range(1, REPEATS + 1):
            print("=" * 70)
            print(f"{title}, запуск {run_index}")
            account, elapsed = run_experiment(thread_safe)
            net: int = journal_net(account)
            expected_from_journal: int = account.initial_balance + net
            journal_balance: int = account.initial_balance + net
            deposits: int = sum(1 for op, _, ok, _ in account.journal if op == "deposit" and ok)
            withdrawals: int = sum(1 for op, _, ok, _ in account.journal if op == "withdraw" and ok)
            rejected: int = sum(1 for _, _, ok, _ in account.journal if not ok)
            print(f"Начальный баланс: {account.initial_balance} руб.")
            print(
                f"Записей в журнале: {len(account.journal)}; пополнений: {deposits}; успешных "
                f"снятий: {withdrawals}; отказов: {rejected}"
            )
            print(f"Итоговый баланс: {account.balance} руб.")
            print(f"Баланс по журналу: {journal_balance} руб.")
            print(f"Совпадение баланса и журнала: {account.balance == expected_from_journal}")
            print(f"Баланс неотрицателен: {account.balance >= 0}")
            print(f"Время выполнения: {elapsed:.4f} с")


if __name__ == "__main__":
    main()
