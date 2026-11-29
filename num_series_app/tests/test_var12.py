"""Тесты индивидуального варианта 12."""
import pytest
from num_series.var12 import best_window_by_rmse

class TestBestWindow:
    def test_basic_calculation(self):

        data = [1, 2, 3, 4, 5]
        
        best, scores = best_window_by_rmse(
            data,
            [1, 2]
        )

        assert best == 1

        assert scores[1] == pytest.approx(0.0)

        assert scores[2] == pytest.approx(0.5)

    def test_invalid_windows_are_skipped(self):

        data = [1, 2, 3, 4, 5]

        best, scores = best_window_by_rmse(
            data,
            [0, 2, 99, -1]
        )

        assert best == 2

        assert set(scores) == {2}

    def test_all_invalid_windows_raise(self):

        with pytest.raises(ValueError):

            best_window_by_rmse(
                [1, 2, 3],
                [0, -1, 10]
            )

    def test_empty_data_raises(self):

        with pytest.raises(ValueError):

            best_window_by_rmse(
                [],
                [1, 2]
            )

    def test_window_equals_length(self):

        best, scores = best_window_by_rmse(
            [1, 2, 3],
            [3]
        )

        assert best == 3

        assert scores[3] == pytest.approx(1.0)
