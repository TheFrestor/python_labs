import timeit
from collections import deque
from pathlib import Path

from src.lab04.io_txt_csv import write_csv
from src.lab10.linked_list import ll_prepend


def bench_queue(n: int) -> tuple[float, float]:
    """Сравнить удаление первого элемента из list и deque."""
    lst = list(range(n))
    dq = deque(range(n))

    list_time = timeit.timeit(lambda: lst.pop(0), number=n)
    deque_time = timeit.timeit(lambda: dq.popleft(), number=n)

    return list_time, deque_time


def bench_prepend(n: int) -> tuple[float, float]:
    """Сравнить вставку в начало list и связного списка."""
    lst = []
    head = None

    def insert_into_list():
        lst.insert(0, 1)

    def insert_into_linked_list():
        nonlocal head
        head = ll_prepend(head, 1)

    list_time = timeit.timeit(insert_into_list, number=n)
    linked_list_time = timeit.timeit(insert_into_linked_list, number=n)

    return list_time, linked_list_time


def main() -> None:
    """Запустить замеры, вывести таблицу и сохранить CSV."""
    rows = []

    print(f"{'Операция':<22} {'n':>8} {'list, с':>12} {'другая, с':>12} {'разница':>10}")
    print("-" * 70)

    for n in (10_000, 100_000):
        for operation, benchmark in (
            ("Очередь: удаление", bench_queue),
            ("Вставка в начало", bench_prepend),
        ):
            list_time, other_time = benchmark(n)
            ratio = list_time / other_time

            print(
                f"{operation:<22} {n:>8} "
                f"{list_time:>12.6f} {other_time:>12.6f} {ratio:>9.2f}x"
            )
            rows.append((operation, n, list_time, other_time, ratio))

    project_root = Path(__file__).resolve().parents[2]
    csv_path = project_root / "data" / "lab10" / "bench.csv"
    write_csv(
        rows,
        csv_path,
        header=("operation", "n", "list_seconds", "other_seconds", "list_times_slower"),
    )
    print(f"\nРезультаты сохранены: {csv_path}")


if __name__ == "__main__":
    main()