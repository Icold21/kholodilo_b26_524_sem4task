import queue
import random
import threading
import time

PRODUCER_COUNT: int = 2
CONSUMER_COUNT: int = 3
ORDERS_PER_PRODUCER: int = 10
REPEATS: int = 2
PRODUCTS: list[str] = ["ноутбук", "смартфон", "наушники", "монитор", "клавиатура"]


def producer(
    producer_id: int,
    order_queue: queue.Queue[tuple[int, str, int] | None],
    id_lock: threading.Lock,
    next_id: list[int],
) -> None:
    for _ in range(ORDERS_PER_PRODUCER):
        with id_lock:
            order_id: int = next_id[0]
            next_id[0] += 1
        product: str = random.choice(PRODUCTS)
        quantity: int = random.randint(1, 5)
        order: tuple[int, str, int] = (order_id, product, quantity)
        order_queue.put(order)
        print(f"  Производитель {producer_id} создал заказ #{order_id}: {product} x {quantity}")
        time.sleep(random.uniform(0.005, 0.02))


def consumer(
    consumer_id: int,
    order_queue: queue.Queue[tuple[int, str, int] | None],
    processed: list[tuple[int, str, int, int]],
    processed_lock: threading.Lock,
) -> None:
    while True:
        item: tuple[int, str, int] | None = order_queue.get()
        try:
            if item is None:
                print(f"  Потребитель {consumer_id} завершает работу")
                return
            order_id, product, quantity = item
            time.sleep(random.uniform(0.03, 0.07))
            with processed_lock:
                processed.append((order_id, product, quantity, consumer_id))
            print(
                f"  Потребитель {consumer_id} обработал заказ #{order_id}: {product} x {quantity}"
            )
        finally:
            order_queue.task_done()


def run_once() -> tuple[list[tuple[int, str, int, int]], float]:
    order_queue: queue.Queue[tuple[int, str, int] | None] = queue.Queue(maxsize=8)
    id_lock: threading.Lock = threading.Lock()
    next_id: list[int] = [1]
    processed: list[tuple[int, str, int, int]] = []
    processed_lock: threading.Lock = threading.Lock()
    producers: list[threading.Thread] = [
        threading.Thread(target=producer, args=(producer_id, order_queue, id_lock, next_id))
        for producer_id in range(1, PRODUCER_COUNT + 1)
    ]
    consumers: list[threading.Thread] = [
        threading.Thread(
            target=consumer, args=(consumer_id, order_queue, processed, processed_lock)
        )
        for consumer_id in range(1, CONSUMER_COUNT + 1)
    ]
    start: float = time.perf_counter()
    for thread in consumers:
        thread.start()
    for thread in producers:
        thread.start()
    for thread in producers:
        thread.join()
    for _ in consumers:
        order_queue.put(None)
    order_queue.join()
    for thread in consumers:
        thread.join()
    elapsed: float = time.perf_counter() - start
    return processed, elapsed


def main() -> None:
    total_orders: int = PRODUCER_COUNT * ORDERS_PER_PRODUCER
    times: list[float] = []
    for index in range(1, REPEATS + 1):
        print("=" * 70)
        print(f"Запуск {index}")
        processed, elapsed = run_once()
        times.append(elapsed)
        ids: list[int] = [order_id for order_id, _, _, _ in processed]
        expected_quantity: int = sum(quantity for order_id, _, quantity, _ in processed)
        print(f"Обработано заказов: {len(processed)} из {total_orders}")
        print(
            f"Уникальных идентификаторов: {len(set(ids))}; всего единиц товара: {expected_quantity}"
        )
        print(
            f"Проверка полноты и уникальности: {len(processed) == total_orders and len(set(ids)) == total_orders}"
        )
        print(f"Время выполнения: {elapsed:.4f} с")
    print(f"Среднее время: {sum(times) / len(times):.4f} с")


if __name__ == "__main__":
    main()
