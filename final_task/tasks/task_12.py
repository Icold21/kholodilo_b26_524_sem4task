import concurrent.futures
import time

ITERATIONS: int = 1000
BETA: float = 0.6
GAMMA: float = 0.2
DT: float = 0.1
REPEATS: int = 3
WORKERS: int = 4
SETTLEMENTS: list[tuple[str, int, int]] = [
    ("Город-1", 100_000, 50),
    ("Город-2", 250_000, 120),
    ("Город-3", 80_000, 30),
    ("Город-4", 1_000_000, 500),
    ("Город-5", 150_000, 80),
    ("Город-6", 60_000, 10),
    ("Город-7", 500_000, 200),
    ("Город-8", 300_000, 150),
    ("Город-9", 120_000, 60),
    ("Город-10", 900_000, 300),
    ("Город-11", 75_000, 25),
    ("Город-12", 200_000, 100),
]


def simulate_settlement(settlement: tuple[str, int, int]) -> tuple[str, int, int]:
    name, population, initial_infected = settlement
    susceptible: float = float(population - initial_infected)
    infected: float = float(initial_infected)
    recovered: float = 0.0
    total_population: float = float(population)
    for _ in range(ITERATIONS):
        new_infections: float = BETA * susceptible * infected / total_population * DT
        new_infections = min(new_infections, susceptible)
        new_recoveries: float = min(GAMMA * infected * DT, infected)
        susceptible -= new_infections
        infected += new_infections - new_recoveries
        recovered += new_recoveries
    return name, int(round(infected)), int(round(infected + recovered))


def run_sequential(
    settlements: list[tuple[str, int, int]],
) -> tuple[list[tuple[str, int, int]], float]:
    start: float = time.perf_counter()
    results: list[tuple[str, int, int]] = [simulate_settlement(item) for item in settlements]
    return results, time.perf_counter() - start


def run_parallel(
    settlements: list[tuple[str, int, int]],
) -> tuple[list[tuple[str, int, int]], float]:
    start: float = time.perf_counter()
    with concurrent.futures.ProcessPoolExecutor(max_workers=WORKERS) as executor:
        results: list[tuple[str, int, int]] = list(executor.map(simulate_settlement, settlements))
    return results, time.perf_counter() - start


def main() -> None:
    sequential_runs: list[tuple[list[tuple[str, int, int]], float]] = [
        run_sequential(SETTLEMENTS) for _ in range(REPEATS)
    ]
    parallel_runs: list[tuple[list[tuple[str, int, int]], float]] = [
        run_parallel(SETTLEMENTS) for _ in range(REPEATS)
    ]
    sequential_results: list[tuple[str, int, int]] = sequential_runs[-1][0]
    parallel_results: list[tuple[str, int, int]] = parallel_runs[-1][0]
    print("Результаты моделирования (населённый пункт: текущих заражённых, всего переболевших):")
    for name, current_infected, total_infected in sequential_results:
        print(f"  {name}: {current_infected} / {total_infected}")
    print(
        f"Результаты последовательного и параллельного вариантов совпадают: {sequential_results == parallel_results}"
    )
    sequential_time: float = sum(elapsed for _, elapsed in sequential_runs) / REPEATS
    parallel_time: float = sum(elapsed for _, elapsed in parallel_runs) / REPEATS
    print(f"Среднее время последовательно: {sequential_time:.4f} с")
    print(f"Среднее время ProcessPoolExecutor: {parallel_time:.4f} с")
    print(
        f"Отношение времени параллельного варианта к последовательному: {parallel_time / sequential_time:.2f}x"
    )
    print("Масштабирование по числу населённых пунктов:")
    for count in [4, 8, 16, 32, 64]:
        scaled: list[tuple[str, int, int]] = [
            (f"Населённый пункт-{index}", 100_000 + index * 1000, 50 + index % 20)
            for index in range(count)
        ]
        _, sequential_elapsed = run_sequential(scaled)
        _, parallel_elapsed = run_parallel(scaled)
        print(
            f"  count={count:2d}: последовательно={sequential_elapsed:.4f} с, параллельно={parallel_elapsed:.4f} "
            f"с"
        )


if __name__ == "__main__":
    main()
