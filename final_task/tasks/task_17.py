import asyncio
import random
import time

ORDER_COUNT: int = 15
LIMITS: list[int] = [1, 3, 5, 15]
REPEATS: int = 2


async def process_order(
    order_id: int,
    semaphore: asyncio.Semaphore,
    state: dict[str, int],
) -> tuple[int, str]:
    async with semaphore:
        state["active"] += 1
        state["max_active"] = max(state["max_active"], state["active"])
        print(f"  Заказ {order_id}: старт, одновременно выполняется: {state['active']}")
        duration: float = random.uniform(1.0, 4.0)
        await asyncio.sleep(duration)
        state["active"] -= 1
        print(f"  Заказ {order_id}: завершён за {duration:.2f} с")
        return order_id, "обработан"


async def run_with_limit(limit: int) -> tuple[list[tuple[int, str]], int, float]:
    semaphore: asyncio.Semaphore = asyncio.Semaphore(limit)
    state: dict[str, int] = {"active": 0, "max_active": 0}
    start: float = time.perf_counter()
    results: list[tuple[int, str]] = list(
        await asyncio.gather(
            *(process_order(order_id, semaphore, state) for order_id in range(1, ORDER_COUNT + 1))
        )
    )
    elapsed: float = time.perf_counter() - start
    return results, state["max_active"], elapsed


def main() -> None:
    for limit in LIMITS:
        times: list[float] = []
        last_results: list[tuple[int, str]] = []
        last_max_active: int = 0
        for run_index in range(1, REPEATS + 1):
            print("=" * 70)
            print(f"Ограничение семафора: {limit}, запуск {run_index}")
            results, max_active, elapsed = asyncio.run(run_with_limit(limit))
            times.append(elapsed)
            last_results = results
            last_max_active = max_active
            print(
                f"Обработано заказов: {len(results)}; максимум одновременно выполняемых "
                f"задач: {max_active}; время: {elapsed:.2f} с"
            )
        print(
            f"Семафор {limit}: среднее время {sum(times) / len(times):.2f} с, подтверждённый "
            f"максимум одновременных задач {last_max_active}, успешно обработано {len(last_results)} "
            f"заказов"
        )


if __name__ == "__main__":
    main()
