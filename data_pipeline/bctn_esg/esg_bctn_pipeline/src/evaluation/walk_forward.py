import bisect
from dataclasses import dataclass
from datetime import date, timedelta
from typing import List, Dict, Any, Tuple, Optional

@dataclass
class TimeSeriesSplit:
    split_id: int
    train_end_date: date
    val_end_date: date
    test_end_date: date
    train_years: List[int]
    val_years: List[int]
    test_years: List[int]

class WalkForwardSplitter:
    """
    Manages Point-in-Time Walk-Forward Validation time-series splits for FinSTAR.
    Guarantees no future lookahead leakage across folds.
    """

    DEFAULT_SPLITS = [
        TimeSeriesSplit(
            split_id=1,
            train_end_date=date(2022, 12, 31),
            val_end_date=date(2023, 6, 30),
            test_end_date=date(2023, 12, 31),
            train_years=[2020, 2021, 2022],
            val_years=[2023],
            test_years=[2023]
        ),
        TimeSeriesSplit(
            split_id=2,
            train_end_date=date(2023, 12, 31),
            val_end_date=date(2024, 6, 30),
            test_end_date=date(2024, 12, 31),
            train_years=[2020, 2021, 2022, 2023],
            val_years=[2024],
            test_years=[2024]
        ),
        TimeSeriesSplit(
            split_id=3,
            train_end_date=date(2024, 12, 31),
            val_end_date=date(2025, 6, 30),
            test_end_date=date(2025, 12, 31),
            train_years=[2020, 2021, 2022, 2023, 2024],
            val_years=[2025],
            test_years=[2025]
        )
    ]

    def __init__(
        self,
        splits: Optional[List[TimeSeriesSplit]] = None,
        trading_calendar: Optional[List[date]] = None,
        horizon_sessions: int = 5,
        embargo_sessions: int = 5
    ):
        self.splits = splits or self.DEFAULT_SPLITS
        self.trading_calendar = sorted(trading_calendar) if trading_calendar else None
        self.horizon_sessions = horizon_sessions
        self.embargo_sessions = embargo_sessions

    def embargo_end(self, boundary: date) -> date:
        """Last date of the embargo window: the first `embargo_sessions` sessions after a segment boundary."""
        if self.embargo_sessions <= 0:
            return boundary
        if self.trading_calendar:
            j = bisect.bisect_right(self.trading_calendar, boundary) + self.embargo_sessions - 1
            return self.trading_calendar[j] if j < len(self.trading_calendar) else date.max
        return boundary + timedelta(days=3 * self.embargo_sessions)  # same conservative shortcut as above

    def label_end_date(self, pred_date: date) -> date:
        """Date of the session whose price defines the label (prediction_date + horizon sessions)."""
        if self.trading_calendar:
            j = bisect.bisect_left(self.trading_calendar, pred_date) + self.horizon_sessions
            return self.trading_calendar[j] if j < len(self.trading_calendar) else date.max
        # shortcut: no calendar -> conservative 3 calendar days per session (over-purges, covers Tet breaks);
        # pass trading_calendar (finstar.ohlcv_daily dates) for exact sessions.
        return pred_date + timedelta(days=3 * self.horizon_sessions)

    def split_dataset(
        self,
        samples: List[Dict[str, Any]],
        split_id: int
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
        target_split = next((s for s in self.splits if s.split_id == split_id), None)
        if not target_split:
            raise ValueError(f"Split ID {split_id} not found.")

        train_set = []
        val_set = []
        test_set = []

        for sample in samples:
            pred_date = sample["prediction_date"]
            if isinstance(pred_date, str):
                pred_date = date.fromisoformat(pred_date)

            # Purge: a sample stays in its segment only if its label window ends inside that segment
            # (exact label_end_date from finstar.labels when provided).
            # Embargo: the first `embargo_sessions` sessions after each boundary are dropped.
            label_end = sample.get("label_end_date") or self.label_end_date(pred_date)
            if isinstance(label_end, str):
                label_end = date.fromisoformat(label_end)
            if pred_date <= target_split.train_end_date:
                if label_end <= target_split.train_end_date:
                    train_set.append(sample)
            elif pred_date <= target_split.val_end_date:
                if pred_date > self.embargo_end(target_split.train_end_date) and label_end <= target_split.val_end_date:
                    val_set.append(sample)
            elif pred_date <= target_split.test_end_date:
                if pred_date > self.embargo_end(target_split.val_end_date):
                    test_set.append(sample)

        return train_set, val_set, test_set
