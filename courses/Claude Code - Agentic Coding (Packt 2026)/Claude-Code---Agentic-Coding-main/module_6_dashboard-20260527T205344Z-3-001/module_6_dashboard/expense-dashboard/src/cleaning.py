"""Load and normalise the raw expenses extract.

The raw file is never modified. `load_expenses` returns a clean DataFrame plus a
record of every fix applied, so the dashboard can show its working.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "expenses.csv"

# Keys are normalised spellings: lower-case, trimmed, dots removed.
CATEGORY_ALIASES: dict[str, str] = {
    "it": "IT",
    "information technology": "IT",
    "marketing": "Marketing",
    "mktg": "Marketing",
    "travel": "Travel",
    "office supplies": "Office Supplies",
    "facilities": "Facilities",
    "equipment": "Equipment",
    "equip": "Equipment",
    "professional services": "Professional Services",
    "prof svcs": "Professional Services",
}

CANONICAL_CATEGORIES = sorted(set(CATEGORY_ALIASES.values()))
UNMAPPED_CATEGORY = "Uncategorized"


@dataclass
class CleaningReport:
    rows_raw: int = 0
    rows_clean: int = 0
    category_spellings_raw: int = 0
    category_rows_remapped: int = 0
    vendor_rows_trimmed: int = 0
    unmapped_categories: list[str] = field(default_factory=list)
    dropped: pd.DataFrame = field(default_factory=pd.DataFrame)


def _normalise_key(value: str) -> str:
    return " ".join(value.replace(".", "").lower().split())


def normalise_category(value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        return UNMAPPED_CATEGORY
    return CATEGORY_ALIASES.get(_normalise_key(value), UNMAPPED_CATEGORY)


def clean_expenses(raw: pd.DataFrame) -> tuple[pd.DataFrame, CleaningReport]:
    report = CleaningReport(rows_raw=len(raw))
    df = raw.copy()

    for col in ("category", "department", "vendor"):
        df[col] = df[col].astype("string")

    raw_category = df["category"].fillna("")
    df["category"] = raw_category.map(normalise_category)
    report.category_spellings_raw = raw_category.nunique()
    report.category_rows_remapped = int((raw_category != df["category"]).sum())
    report.unmapped_categories = sorted(
        raw_category[df["category"] == UNMAPPED_CATEGORY].str.strip().unique().tolist()
    )

    vendor_trimmed = df["vendor"].str.strip()
    report.vendor_rows_trimmed = int((df["vendor"] != vendor_trimmed).sum())
    df["vendor"] = vendor_trimmed
    df["department"] = df["department"].str.strip()

    df["date"] = pd.to_datetime(df["date"].astype("string").str.strip(),
                                errors="coerce", format="%Y-%m-%d")
    df["amount"] = pd.to_numeric(df["amount"].astype("string").str.strip(), errors="coerce")

    missing_date = df["date"].isna()
    missing_amount = df["amount"].isna()
    bad = missing_date | missing_amount
    dropped = raw.loc[bad].copy()
    dropped["reason"] = [
        " and ".join(r for r, flag in (("missing or invalid date", d), ("missing or invalid amount", a)) if flag)
        for d, a in zip(missing_date[bad], missing_amount[bad])
    ]
    report.dropped = dropped.reset_index(drop=True)

    df = df.loc[~bad].sort_values("date", kind="stable").reset_index(drop=True)
    df["category"] = df["category"].astype(str)
    df["department"] = df["department"].astype(str)
    df["vendor"] = df["vendor"].astype(str)
    report.rows_clean = len(df)
    return df, report


def load_expenses(path: str | Path = DEFAULT_PATH) -> tuple[pd.DataFrame, CleaningReport]:
    raw = pd.read_csv(path, dtype={"date": "string", "amount": "string"}, keep_default_na=False,
                      na_values=[""])
    return clean_expenses(raw)
