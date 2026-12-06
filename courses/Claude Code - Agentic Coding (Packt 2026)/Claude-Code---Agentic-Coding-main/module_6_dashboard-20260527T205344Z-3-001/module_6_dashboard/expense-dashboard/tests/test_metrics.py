"""Metric tests. Expected values are computed independently from the raw CSV
with the csv module (string-compare ISO dates) rather than via pandas."""

import csv

import pandas as pd
import pytest

from cleaning import DEFAULT_PATH, load_expenses
from metrics import (comparison_periods, detect_anomalies, monthly_trend, period_totals,
                     spend_by_category)

AS_OF = pd.Timestamp("2026-04-30")


@pytest.fixture(scope="module")
def df():
    return load_expenses()[0]


@pytest.fixture(scope="module")
def raw_rows():
    with open(DEFAULT_PATH, newline="") as fh:
        return [r for r in csv.DictReader(fh) if r["date"].strip() and r["amount"].strip()]


def raw_sum(rows, start, end, category=None):
    return sum(float(r["amount"]) for r in rows
               if start <= r["date"].strip() <= end
               and (category is None or r["category"].strip().lower().replace(".", "") in category))


def test_ytd_periods():
    cur, prior = comparison_periods(AS_OF, "ytd")
    assert (cur.start, cur.end) == (pd.Timestamp("2026-01-01"), AS_OF)
    assert (prior.start, prior.end) == (pd.Timestamp("2025-01-01"), pd.Timestamp("2025-04-30"))


def test_ttm_periods():
    cur, prior = comparison_periods(AS_OF, "ttm")
    assert (cur.start, cur.end) == (pd.Timestamp("2025-05-01"), AS_OF)
    assert (prior.start, prior.end) == (pd.Timestamp("2024-05-01"), pd.Timestamp("2025-04-30"))


def test_unknown_mode_rejected():
    with pytest.raises(ValueError):
        comparison_periods(AS_OF, "qtd")


@pytest.mark.parametrize("mode, cur, prior", [
    ("ytd", ("2026-01-01", "2026-04-30"), ("2025-01-01", "2025-04-30")),
    ("ttm", ("2025-05-01", "2026-04-30"), ("2024-05-01", "2025-04-30")),
])
def test_period_totals_match_raw(df, raw_rows, mode, cur, prior):
    t = period_totals(df, AS_OF, mode)
    assert t["current_total"] == pytest.approx(raw_sum(raw_rows, *cur), abs=0.01)
    assert t["prior_total"] == pytest.approx(raw_sum(raw_rows, *prior), abs=0.01)
    assert t["change"] == pytest.approx(t["current_total"] - t["prior_total"])
    assert t["change_pct"] == pytest.approx(t["change"] / t["prior_total"])


def test_ttm_covers_every_dated_row(df):
    t = period_totals(df, AS_OF, "ttm")
    assert t["current_total"] + t["prior_total"] == pytest.approx(df["amount"].sum())


def test_monthly_trend_complete_and_reconciles(df, raw_rows):
    m = monthly_trend(df)
    assert len(m) == 24
    assert m["total"].sum() == pytest.approx(df["amount"].sum())
    assert m["transactions"].sum() == len(df)
    nov25 = m.loc[m["month"] == pd.Period("2025-11", "M"), "total"].item()
    assert nov25 == pytest.approx(raw_sum(raw_rows, "2025-11-01", "2025-11-30"), abs=0.01)


def test_monthly_trend_fills_empty_months_with_zero(df):
    sub = df[df["date"].dt.month != 6]  # remove every June
    m = monthly_trend(sub, df["date"].min(), df["date"].max())
    assert len(m) == 24
    assert (m.loc[m["month"].dt.month == 6, "total"] == 0).all()


def test_spend_by_category(df, raw_rows):
    c = spend_by_category(df, AS_OF, "ytd")
    assert len(c) == 7
    assert c["current"].is_monotonic_decreasing
    assert c["current"].sum() == pytest.approx(period_totals(df, AS_OF, "ytd")["current_total"])
    assert c["share"].sum() == pytest.approx(1.0)
    it_raw = raw_sum(raw_rows, "2026-01-01", "2026-04-30", category={"it", "information technology"})
    assert c.set_index("category").loc["IT", "current"] == pytest.approx(it_raw, abs=0.01)


def test_anomalies_flag_the_known_outliers(df):
    a = detect_anomalies(df)
    flagged = a[a["is_anomaly"]].set_index("date")
    assert len(flagged) == 8
    expected = {("2025-11-04", 85000.0), ("2025-09-12", 45000.0), ("2026-01-08", 35000.0),
                ("2026-03-18", 32000.0), ("2024-12-01", 28000.0), ("2026-02-15", 25000.0),
                ("2025-07-22", 12500.0), ("2025-08-30", 4200.0)}
    assert {(d.strftime("%Y-%m-%d"), amt) for d, amt in flagged["amount"].items()} == expected


def test_anomaly_is_relative_to_category():
    """$3,000 is normal for consulting but extreme for office supplies."""
    rows = [("Professional Services", v) for v in (2500, 2800, 3000, 3100, 3300, 2900, 3000)]
    rows += [("Office Supplies", v) for v in (90, 110, 100, 120, 95, 105, 3000)]
    d = pd.DataFrame(rows, columns=["category", "amount"])
    a = detect_anomalies(d)
    assert a["is_anomaly"].tolist() == [False] * 13 + [True]


def test_constant_category_has_no_anomalies():
    d = pd.DataFrame({"category": ["X"] * 5, "amount": [100.0] * 5})
    assert not detect_anomalies(d)["is_anomaly"].any()
