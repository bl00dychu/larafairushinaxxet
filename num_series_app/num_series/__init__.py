"""
Пакет алгоритмической обработки числовых рядов.
Публичный API:
- генерация числовых рядов;
- статистические показатели;
- скользящие средние;
- работа с файлами.
"""

from .generator import (
    random_series,
    sine_series,
    trend_series,
    var12_series
)
from .stats import (
    mean,
    median,
    spread,
    summarize,
)
from .moving_average import (
    simple_moving_average,
    centered_moving_average,
    exponential_moving_average,
    simple_moving_average_deque,
    benchmark_moving_average,
)
from .deque_average import (
    simple_moving_average_deque as simple_moving_average_deque_classic,
    centered_moving_average_deque,
    exponential_moving_average_deque,
)
from .io_json import (
    save_series_json,
    load_series_json,
)
from .io_file import (
    load_series_txt,
    load_series_csv,
    load_series_auto,
)

from .var12 import best_window_by_rmse

__all__ = [
    "random_series",
    "sine_series",
    "trend_series",
    "mean",
    "median",
    "spread",
    "summarize",
    "simple_moving_average",
    "centered_moving_average",
    "exponential_moving_average",
    "simple_moving_average_deque",
    "simple_moving_average_deque_classic",
    "centered_moving_average_deque",
    "exponential_moving_average_deque",
    "benchmark_moving_average",
    "save_series_json",
    "load_series_json",
    "load_series_txt",
    "load_series_csv",
    "load_series_auto",
    "var12_series",
    "best_window_by_rmse",
]

__version__ = "1.1.0"