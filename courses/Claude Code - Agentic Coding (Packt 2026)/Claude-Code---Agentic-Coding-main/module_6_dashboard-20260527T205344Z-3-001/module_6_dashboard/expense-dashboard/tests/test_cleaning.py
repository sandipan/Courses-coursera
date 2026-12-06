import pandas as pd
import pytest

from cleaning import CANONICAL_CATEGORIES, clean_expenses, load_expenses, normalise_category


@pytest.fixture(scope="module")
def loaded():
    return load_expenses()


@pytest.mark.parametrize("raw, expected", [
    ("IT", "IT"), ("  it ", "IT"), ("I.T.", "IT"), (" Information Technology ", "IT"),
    ("MKTG", "Marketing"), ("marketing", "Marketing"),
    ("EQUIP", "Equipment"), ("Prof Svcs", "Professional Services"),
    ("Office supplies", "Office Supplies"), ("TRAVEL", "Travel"),
    ("Snacks", "Uncategorized"), ("", "Uncategorized"), (None, "Uncategorized"),
])
def test_normalise_category(raw, expected):
    assert normalise_category(raw) == expected


def test_real_file_maps_to_exactly_seven_categories(loaded):
    df, report = loaded
    assert sorted(df["category"].unique()) == CANONICAL_CATEGORIES
    assert len(CANONICAL_CATEGORIES) == 7
    assert report.unmapped_categories == []


def test_vendors_trimmed_and_deduplicated(loaded):
    df, _ = loaded
    assert df["vendor"].nunique() == 36
    assert (df["vendor"] == df["vendor"].str.strip()).all()


def test_rows_dropped_only_for_missing_date_or_amount(loaded):
    df, report = loaded
    assert report.rows_raw == 2108
    assert len(report.dropped) == 10
    assert report.rows_clean == len(df) == report.rows_raw - len(report.dropped)
    assert set(report.dropped["reason"]) == {"missing or invalid date", "missing or invalid amount"}
    assert df["date"].notna().all() and df["amount"].notna().all()


def test_amounts_preserved_exactly(loaded):
    """Cleaning must not change any amount: compare against a plain-text parse."""
    df, _ = loaded
    import csv
    from cleaning import DEFAULT_PATH
    with open(DEFAULT_PATH, newline="") as fh:
        expected = sum(float(r["amount"]) for r in csv.DictReader(fh)
                       if r["amount"].strip() and r["date"].strip())
    assert df["amount"].sum() == pytest.approx(expected, abs=0.005)


def test_unparseable_values_are_dropped_not_guessed():
    raw = pd.DataFrame({
        "date": ["2025-01-01", "01/02/2025", "2025-01-03"],
        "category": ["IT", "IT", "IT"],
        "amount": ["10.00", "20.00", "abc"],
        "department": ["HR", "HR", "HR"],
        "vendor": ["AWS", "AWS", "AWS"],
    })
    df, report = clean_expenses(raw)
    assert len(df) == 1
    assert list(report.dropped["reason"]) == ["missing or invalid date", "missing or invalid amount"]
