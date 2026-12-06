"""Pure metric functions. Every number on the dashboard comes from here.

All functions take the cleaned DataFrame (columns: date, category, amount,
department, vendor) and return plain values or DataFrames - no UI code.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
import pandas as pd

PeriodMode = Literal["ytd", "ttm"]

# Robust z-score threshold (Iglewicz & Hoaglin's conventional 3.5).
ANOMALY_THRESHOLD = 3.5
MAD_TO_SIGMA = 1.4826


@dataclass(frozen=True)
class Period:
    start: pd.Timestamp
    end: pd.Timestamp  # inclusive

    def mask(self, dates: pd.Series) -> pd.Series:
        return (dates >= self.start) & (dates <= self.end)

    def label(self) -> str:
        return f"{self.start:%b %d, %Y} – {self.end:%b %d, %Y}"


def comparison_periods(as_of: pd.Timestamp, mode: PeriodMode) -> tuple[Period, Period]:
    """Current period ending at `as_of` and the same span one year earlier."""
    as_of = pd.Timestamp(as_of).normalize()
    if mode == "ytd":
        start = pd.Timestamp(year=as_of.year, month=1, day=1)
    elif mode == "ttm":
        start = as_of - pd.DateOffset(years=1) + pd.Timedelta(days=1)
    else:
        raise ValueError(f"unknown period mode: {mode!r}")
    one_year = pd.DateOffset(years=1)
    return Period(start, as_of), Period(start - one_year, as_of - one_year)


def period_totals(df: pd.DataFrame, as_of: pd.Timestamp, mode: PeriodMode) -> dict:
    current, prior = comparison_periods(as_of, mode)
    cur_total = float(df.loc[current.mask(df["date"]), "amount"].sum())
    prior_total = float(df.loc[prior.mask(df["date"]), "amount"].sum())
    change = cur_total - prior_total
    return {
        "current": current,
        "prior": prior,
        "current_total": cur_total,
        "prior_total": prior_total,
        "change": change,
        "change_pct": (change / prior_total) if prior_total else None,
    }


def monthly_trend(df: pd.DataFrame, start: pd.Timestamp | None = None,
                  end: pd.Timestamp | None = None) -> pd.DataFrame:
    """Spend per calendar month. Months with no rows appear as 0, not gaps.

    Pass `start`/`end` (normally the full dataset's range) so that filtering to
    a department doesn't shorten the axis.
    """
    start = pd.Timestamp(start if start is not None else df["date"].min())
    end = pd.Timestamp(end if end is not None else df["date"].max())
    months = pd.period_range(start.to_period("M"), end.to_period("M"), freq="M")
    by_month = df.groupby(df["date"].dt.to_period("M"))
    out = pd.DataFrame({
        "total": by_month["amount"].sum(),
        "transactions": by_month["amount"].size(),
    }).reindex(months, fill_value=0)
    out.index.name = "month"
    out = out.reset_index()
    out["month_start"] = out["month"].dt.to_timestamp()
    return out[["month", "month_start", "total", "transactions"]]


def spend_by_category(df: pd.DataFrame, as_of: pd.Timestamp, mode: PeriodMode) -> pd.DataFrame:
    """Current vs prior period spend per category, largest current spend first."""
    current, prior = comparison_periods(as_of, mode)
    cur = df.loc[current.mask(df["date"])].groupby("category")["amount"].sum()
    pri = df.loc[prior.mask(df["date"])].groupby("category")["amount"].sum()
    out = pd.DataFrame({"current": cur, "prior": pri}).fillna(0.0)
    out["change"] = out["current"] - out["prior"]
    out["change_pct"] = out["change"] / out["prior"].replace(0, np.nan)
    total = out["current"].sum()
    out["share"] = out["current"] / total if total else 0.0
    out.index.name = "category"
    return out.sort_values("current", ascending=False).reset_index()


def detect_anomalies(df: pd.DataFrame, threshold: float = ANOMALY_THRESHOLD) -> pd.DataFrame:
    """Flag expenses unusually high *for their category*.

    Uses a robust z-score on log(amount) within each category: distance from
    the category median measured in MADs. Log scale because spend is
    right-skewed; median/MAD so the outliers themselves don't inflate the
    baseline. Returns `df` with added columns: category_median, times_median,
    score, is_anomaly.
    """
    out = df.copy()
    log_amt = np.log(out["amount"].clip(lower=0.01))
    grouped = log_amt.groupby(out["category"])
    med = grouped.transform("median")
    mad = grouped.transform(lambda s: (s - s.median()).abs().median())
    scale = (MAD_TO_SIGMA * mad).replace(0, np.nan)
    out["score"] = ((log_amt - med) / scale).fillna(0.0)
    out["category_median"] = out.groupby("category")["amount"].transform("median")
    out["times_median"] = out["amount"] / out["category_median"]
    out["is_anomaly"] = out["score"] > threshold
    return out
