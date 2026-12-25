import asyncio
import random
import time

SOURCE_COUNT: int = 10
FAILURE_PROBABILITY: float = 0.3
SEMAPHORE_LIMIT: int = 4
REPEATS: int = 2


async def fetch_data(source_id: int, semaphore: asyncio.Semaphore | None = None) -> tuple[int, str]:
    if semaphore is None:
        return await fetch_impl(source_id)
    async with semaphore:
        return await fetch_impl(source_id)


async def fetch_impl(source_id: int) -> tuple[int, str]:
    print(f"  Источник {source_id}: отправка запроса")
    duration: float = random.uniform(1.0, 5.0)
    await asyncio.sleep(duration)
    if random.random() < FAILURE_PROBABILITY:
        raise RuntimeError(f"Источник {source_id}: ошибка получения данных")
    print(f"  Источник {source_id}: данные получены за {duration:.2f} с")
    return source_id, f"данные_{source_id}"


async def run_gather(
    use_semaphore: bool,
) -> tuple[list[tuple[int, str]], list[tuple[int, str]], float]:
    semaphore: asyncio.Semaphore | None = (
        asyncio.Semaphore(SEMAPHORE_LIMIT) if use_semaphore else None
    )
    start: float = time.perf_counter()
    outcomes = await asyncio.gather(
        *(fetch_data(source_id, semaphore) for source_id in range(1, SOURCE_COUNT + 1)),
        return_exceptions=True,
    )
    elapsed: float = time.perf_counter() - start
    success: list[tuple[int, str]] = []
    errors: list[tuple[int, str]] = []
    for source_id, outcome in zip(range(1, SOURCE_COUNT + 1), outcomes):
        if isinstance(outcome, Exception):
            errors.append((source_id, str(outcome)))
        else:
            success.append(outcome)
    return success, errors, elapsed


def main() -> None:
    random.seed(42)
    for title, use_semaphore in [
        ("asyncio.gather без ограничения", False),
        (f"asyncio.gather с Semaphore({SEMAPHORE_LIMIT})", True),
    ]:
        times: list[float] = []
        last_success: list[tuple[int, str]] = []
        last_errors: list[tuple[int, str]] = []
        for run_index in range(1, REPEATS + 1):
            print("=" * 70)
            print(f"{title}, запуск {run_index}")
            success, errors, elapsed = asyncio.run(run_gather(use_semaphore))
            times.append(elapsed)
            last_success = success
            last_errors = errors
            print(f"Успешные запросы ({len(success)}):")
            for source_id, data in success:
                print(f"  источник {source_id}: {data}")
            print(f"Источники с ошибками ({len(errors)}): {[source_id for source_id, _ in errors]}")
            for source_id, message in errors:
                print(f"  источник {source_id}: {message}")
            print(f"Время выполнения: {elapsed:.2f} с")
        print(f"Среднее время ({title}): {sum(times) / len(times):.2f} с")


if __name__ == "__main__":
    main()
