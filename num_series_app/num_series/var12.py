"""Функции индивидуального варианта 12.
Вариант 12 использует равномерный ряд из [0, 100), вычисляет ошибку
скользящей средней для нескольких окон и выбирает окно с минимальным RMSE.
"""
import math
from typing import Dict, Sequence, Tuple
from .moving_average import simple_moving_average

def best_window_by_rmse(
    data: Sequence[float],
    windows: Sequence[int]
) -> Tuple[int, Dict[int, float]]:
    """
    Находит лучшее окно по минимальному СКО между
    исходным рядом и скользящей средней.

    Сравнение выполняется для индексов i >= window - 1.
    """

    if data is None or len(data) == 0:
        raise ValueError("Исходный ряд пуст")

    scores = {}

    for window in windows:

        # Некорректные окна пропускаем
        if (
            not isinstance(window, int)
            or isinstance(window, bool)
            or window <= 0
            or window > len(data)
        ):
            continue

        sma = simple_moving_average(data, window)

        # SMA[i] соответствует исходному элементу
        # data[i + window - 1]
        errors = [
            data[i + window - 1] - sma[i]
            for i in range(len(sma))
        ]

        rmse = math.sqrt(
            sum(error ** 2 for error in errors)
            / len(errors)
        )

        scores[window] = rmse

    if not scores:
        raise ValueError(
            "Нет допустимых окон для расчёта лучшего окна"
        )

    best_window = min(
        scores,
        key=scores.get
    )

    return best_window, scores


__all__ = [
    "best_window_by_rmse",
]

