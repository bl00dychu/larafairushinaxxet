"""
Главный файл приложения.
Обработка числовых рядов:
- генерация;
- статистический анализ;
- скользящие средние;
- сохранение и загрузка файлов;
- замер производительности.
"""
from __future__ import annotations
import argparse
import csv
import sys
from typing import List, Optional, Tuple
from num_series import (
    random_series,
    sine_series,
    trend_series,
    summarize,
    simple_moving_average,
    centered_moving_average,
    exponential_moving_average,
    save_series_json,
    load_series_auto,
    benchmark_moving_average,
    var12_series,
    simple_moving_average_deque_classic,
    best_window_by_rmse,
)

def build_series(
    kind: str,
    n: int,
    seed: int
) -> List[float]:
    """Генерирует числовой ряд заданного типа."""

    if kind == "random":
        return var12_series(
            n,
            seed=seed
        )

    if kind == "sine":
        return sine_series(
            n,
            amplitude=10,
            frequency=2,
            noise=1.5,
            seed=seed
        )

    if kind == "trend":
        return trend_series(
            n,
            start=0,
            step=1.0,
            noise=0.5,
            seed=seed
        )

    raise ValueError(
        f"Неизвестный тип ряда: {kind!r}"
    )

def obtain_series(
    args: argparse.Namespace
) -> Tuple[List[float], str]:
    """Получает ряд из файла или генератора."""

    if args.load:
        data = load_series_auto(args.load)

        return data, f"файл: {args.load}"

    data = build_series(
        args.kind,
        args.n,
        args.seed
    )

    source = (
        f"сгенерирован ({args.kind}, "
        f"n={args.n}, seed={args.seed})"
    )

    return data, source

def export_series_csv(
    path: str,
    data: List[float],
    sma: Optional[List[float]] = None,
    ema: Optional[List[float]] = None
) -> None:
    """Экспортирует исходный ряд и скользящие средние в CSV."""

    try:
        with open(
            path,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            if sma is None or ema is None:
                writer.writerow(["i", "value"])

                for i, value in enumerate(data):
                    writer.writerow([i, value])

            else:
                writer.writerow([
                    "i",
                    "value",
                ])

                for i, value in enumerate(data):

                    sma_value = (
                        sma[i]
                        if i < len(sma)
                        else ""
                    )

                    ema_value = (
                        ema[i]
                        if i < len(ema)
                        else ""
                    )

                    writer.writerow([
                        i,
                        value,
                        sma_value,
                        ema_value
                    ])

    except OSError as err:
        raise ValueError(
            f"Не удалось записать CSV {path}: {err}"
        ) from err

def print_series(
    title: str,
    values: List[float],
    fmt: str = "{:>10.3f}"
) -> None:
    """Выводит числовой ряд."""

    print(f"\n{title} (n={len(values)}):")

    print(
        " " + " ".join(
            fmt.format(value)
            for value in values
        )
    )

def print_header(source: str) -> None:
    print("=" * 60)

    print(f"Источник данных: {source}")

    print("-" * 60)

def print_stats(stats: dict) -> None:
    """Выводит статистические показатели."""

    print(
        f"Количество элементов : {stats['count']}"
    )

    print(
        f"Среднее арифметическое : "
        f"{stats['mean']:>10.4f}"
    )

    print(
        f"Медиана : "
        f"{stats['median']:>10.4f}"
    )

    print(
        f"Размах (max - min) : "
        f"{stats['spread']:>10.4f}"
    )

    print(
        f"min / max : "
        f"{stats['min']:>10.4f} / "
        f"{stats['max']:.4f}"
    )
def print_footer() -> None:
    print("=" * 60)

def build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки."""

    parser = argparse.ArgumentParser(
        description="Алгоритмическая обработка числовых рядов",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    parser.add_argument(
        "--kind",
        choices=["random", "sine", "trend"],
        default="random",
        help="тип генерируемого ряда"
    )

    parser.add_argument(
        "--n",
        type=int,
        default=500,
        help="количество точек в ряде"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="зерно генератора случайных чисел"
    )

    parser.add_argument(
        "--load",
        metavar="PATH",
        help="загрузить ряд из JSON, TXT или CSV"
    )

    parser.add_argument(
        "--save",
        metavar="PATH",
        help="сохранить ряд в JSON"
    )

    parser.add_argument(
        "--export",
        metavar="FILE",
        help="экспортировать данные в CSV"
    )

    parser.add_argument(
        "--window",
        type=int,
        nargs="+",
        default=[10],
        metavar="K",
        help="одно или несколько размеров окна SMA"
    )

    parser.add_argument(
        "--alpha",
        type=float,
        default=None,
        help="коэффициент сглаживания EMA; по умолчанию 2/(window+1)"
    )

    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="сравнить скорость list и deque"
    )

    return parser

def main(
    argv: Optional[List[str]] = None
) -> int:
    """Главная функция приложения."""

    args = build_parser().parse_args(argv)
    # Получение данных
    try:
        data, source = obtain_series(args)

    except ValueError as err:
        print(
            f"Ошибка получения ряда: {err}",
            file=sys.stderr
        )

        return 1
    # Сохранение в JSON
    if args.save:

        meta = {
            "source": source
        }

        if not args.load:
            meta.update({
                "kind": args.kind,
                "seed": args.seed
            })

        try:
            save_series_json(
                data,
                args.save,
                meta=meta
            )

            print(
                f"[сохранено] {args.save} "
                f"({len(data)} точек)"
            )

        except ValueError as err:
            print(
                f"Ошибка сохранения: {err}",
                file=sys.stderr
            )

            return 1
        
   # Проверка окон
    valid_windows = []

    for window in args.window:

        if window < 1 or window > len(data):

            print(
                f"Предупреждение: окно {window} "
                f"больше длины ряда ({len(data)}). "
                "Окно пропускается.",
                file=sys.stderr
            )

            continue

        if window not in valid_windows:
            valid_windows.append(window)

    if not valid_windows:

        print(
            "Ошибка анализа: нет допустимых окон",
            file=sys.stderr
        )

        return 1

    # Расчёт статистики
    try:

        stats = summarize(data)

        # Поиск лучшего окна
        best_window, rmse_scores = best_window_by_rmse(
            data,
            valid_windows
        )

        results = {}

        # Расчёты для каждого окна
        for window in valid_windows:

            sma_list = simple_moving_average(
                data,
                window
            )

            sma_deque = simple_moving_average_deque_classic(
                data,
                window
            )

            alpha = (
                args.alpha
                if args.alpha is not None
                else 2.0 / (window + 1)
            )

            ema = exponential_moving_average(
                data,
                alpha
            )

            cma = (
                centered_moving_average(data, window)
                if window % 2 == 1
                else None
            )

            timings = (
                benchmark_moving_average(
                    data,
                    window,
                    repeats=1000
                )
                if args.benchmark
                else None
            )

            results[window] = {
                "sma_list": sma_list,
                "sma_deque": sma_deque,
                "ema": ema,
                "cma": cma,
                "alpha": alpha,
                "timings": timings
            }

    except ValueError as err:

        print(
            f"Ошибка анализа: {err}",
            file=sys.stderr
        )

        return 1

    # Экспорт CSV: первое допустимое окно
    if args.export:

        first_window = valid_windows[0]

        try:

            export_series_csv(
                args.export,
                data,
                results[first_window]["sma_list"],
                results[first_window]["ema"]
            )

            print(
                f"[экспортировано] {args.export}"
            )

        except ValueError as err:

            print(
                f"Ошибка экспорта: {err}",
                file=sys.stderr
            )

            return 1
        
    # Вывод результатов
    print_header(source)

    print_stats(stats)

    print_series(
        "Исходный ряд",
        data
    )

    # Вывод результатов для каждого окна
    for window in valid_windows:

        result = results[window]

        print("\n" + "=" * 60)

        print(f"Результаты для окна k = {window}")

        print_series(
            f"SMA list (window={window})",
            result["sma_list"]
        )

        print_series(
            f"SMA deque (window={window})",
            result["sma_deque"]
        )

        print_series(
            f"EMA (window={window}, alpha={result['alpha']:.4f})",
            result["ema"]
        )

        if result["cma"] is not None:

            print_series(
                f"CMA (window={window})",
                result["cma"]
            )

        print(
            f"СКО для окна {window}: "
            f"{rmse_scores[window]:.6f}"
        )

        if result["timings"] is not None:

            print("Время выполнения SMA:")

            print(
                f"list: {result['timings']['list']:.8f} с"
            )

            print(
                f"deque: {result['timings']['deque']:.8f} с"
            )

    print("\n" + "=" * 60)

    print(
        f"Лучшее окно: {best_window}"
    )

    print(
        f"Минимальное СКО: {rmse_scores[best_window]:.6f}"
    )

    print_footer()

if __name__ == "__main__":
    raise SystemExit(main())
