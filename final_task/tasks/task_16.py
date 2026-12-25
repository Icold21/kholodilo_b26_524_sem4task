import asyncio
import random
import time

ORDER_COUNT: int = 10
REPEATS: int = 2


async def process_order(order_id: int) -> tuple[int, str, float]:
    duration: float = random.uniform(1.0, 4.0)
    print(f"Заказ {order_id}: начало обработки")
    await asyncio.sleep(duration)
    print(f"Заказ {order_id}: завершение обработки (длительность {duration:.2f} с)")
    return order_id, "обработан", duration


async def run_sequential() -> tuple[list[tuple[int, str, float]], float]:
    start: float = time.perf_counter()
    results: list[tuple[int, str, float]] = []
    for order_id in range(1, ORDER_COUNT + 1):
        results.append(await process_order(order_id))
    return results, time.perf_counter() - start


async def run_gather() -> tuple[list[tuple[int, str, float]], list[int], float]:
    completion_order: list[int] = []

    async def tracked_order(order_id: int) -> tuple[int, str, float]:
        result: tuple[int, str, float] = await process_order(order_id)
        completion_order.append(order_id)
        return result

    start: float = time.perf_counter()
    results: list[tuple[int, str, float]] = list(
        await asyncio.gather(*(tracked_order(order_id) for order_id in range(1, ORDER_COUNT + 1)))
    )
    return results, completion_order, time.perf_counter() - start


def main() -> None:
    sequential_times: list[float] = []
    sequential_results: list[tuple[int, str, float]] = []
    for _ in range(REPEATS):
        sequential_results, elapsed = asyncio.run(run_sequential())
        sequential_times.append(elapsed)
        print(f"Последовательная обработка, итерация: {elapsed:.2f} с")
    print("Результаты последовательной обработки:")
    for order_id, status, duration in sequential_results:
        print(f"  заказ {order_id}: {status}, ожидание {duration:.2f} с")
    print(f"Среднее время последовательно: {sum(sequential_times) / len(sequential_times):.2f} с")

    concurrent_times: list[float] = []
    concurrent_results: list[tuple[int, str, float]] = []
    completion_order: list[int] = []
    for _ in range(REPEATS):
        concurrent_results, completion_order, elapsed = asyncio.run(run_gather())
        concurrent_times.append(elapsed)
        print(f"Конкурентная обработка, итерация: {elapsed:.2f} с")
    print("Результаты конкурентной обработки:")
    for order_id, status, duration in concurrent_results:
        print(f"  заказ {order_id}: {status}, ожидание {duration:.2f} с")
    print(f"Порядок запуска: {list(range(1, ORDER_COUNT + 1))}")
    print(f"Порядок завершения: {completion_order}")
    print(f"Среднее время конкурентно: {sum(concurrent_times) / len(concurrent_times):.2f} с")


if __name__ == "__main__":
    main()
