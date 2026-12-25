import asyncio
import time


async def worker(number: int) -> str:
    print(f"worker {number}: начало работы")
    try:
        await asyncio.sleep(10.0)
        print(f"worker {number}: завершение работы")
        return f"worker {number} completed"
    except asyncio.CancelledError:
        print(f"worker {number}: получен asyncio.CancelledError, задача отменена")
        raise


def task_state(task: asyncio.Task[str]) -> str:
    if task.cancelled():
        return "отменена"
    if task.done():
        return "завершена"
    return "выполняется"


async def long_operation() -> None:
    tasks: list[asyncio.Task[str]] = [asyncio.create_task(worker(number)) for number in range(1, 6)]
    print("Состояния после создания:", {number: "создана" for number in range(1, 6)})
    start: float = time.perf_counter()
    await asyncio.sleep(3.0)
    print("Через 3 секунды:", {number + 1: task_state(task) for number, task in enumerate(tasks)})
    tasks[1].cancel()
    tasks[3].cancel()
    print("Отменяем задачи worker 2 и worker 4")
    cancelled_results = await asyncio.gather(tasks[1], tasks[3], return_exceptions=True)
    for index, result in zip([2, 4], cancelled_results):
        if isinstance(result, asyncio.CancelledError):
            print(f"Перехвачено asyncio.CancelledError для worker {index}")
    completed_results = await asyncio.gather(tasks[0], tasks[2], tasks[4])
    elapsed: float = time.perf_counter() - start
    print("Результаты завершённых задач:", completed_results)
    print(
        "Итоговые состояния задач:",
        {number + 1: task_state(task) for number, task in enumerate(tasks)},
    )
    print(f"Общее время выполнения: {elapsed:.2f} с")


def main() -> None:
    asyncio.run(long_operation())


if __name__ == "__main__":
    main()
