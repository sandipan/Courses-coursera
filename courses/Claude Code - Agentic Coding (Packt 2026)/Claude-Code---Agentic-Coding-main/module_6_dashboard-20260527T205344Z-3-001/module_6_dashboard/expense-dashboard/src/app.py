"""Expense dashboard - Streamlit UI. Run: streamlit run src/app.py

Display only: every number comes from cleaning.py / metrics.py.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

from cleaning import load_expenses  # noqa: E402
from metrics import (detect_anomalies, monthly_trend, period_totals,  # noqa: E402
                     spend_by_category)

# Chart tokens (dataviz reference palette, light mode).
SERIES = "#257de0"
CRITICAL = "#dc3c3d"
INK = "#191919"
INK_2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
PERIOD_WASH = "rgba(37,125,224,0.07)"
FONT = 'system-ui, -apple-system, "Segoe UI", sans-serif'

PERIODS = {"Year to date": "ytd", "Last 12 months": "ttm"}


def money(x: float, short: bool = False) -> str:
    if short and abs(x) >= 1000:
        return f"${x / 1000:,.1f}K"
    return f"${x:,.0f}"


def pct(x: float | None) -> str:
    return "n/a" if x is None or pd.isna(x) else f"{x:+.1%}"


def base_layout(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(
        height=height, margin=dict(l=8, r=24, t=8, b=8),
        paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family=FONT, color=INK_2, size=13),
        hoverlabel=dict(bgcolor="white", bordercolor=AXIS, font=dict(family=FONT, color=INK)),
        showlegend=False,
    )
    fig.update_xaxes(showgrid=False, linecolor=AXIS, ticks="")
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor=AXIS)
    return fig


@st.cache_data
def load():
    df, report = load_expenses()
    return detect_anomalies(df), report


st.set_page_config(page_title="Expense dashboard", layout="wide")
data, report = load()
as_of = data["date"].max()
first = data["date"].min()

st.title("Company spend")
st.caption(f"Source: expenses.csv · {report.rows_clean:,} transactions · "
           f"{first:%b %Y} – {as_of:%b %Y} · data through {as_of:%b %d, %Y}")

# ---- Filter row: one row, scopes everything below -------------------------
f1, f2, f3 = st.columns([1.2, 2, 1.2])
period_label = f1.radio("Compare", list(PERIODS), horizontal=True)
mode = PERIODS[period_label]
departments = sorted(data["department"].unique())
picked = f2.multiselect("Departments", departments, default=departments,
                        placeholder="All departments")
exclude = f3.toggle("Exclude anomalies", value=False,
                    help="Remove the flagged one-off expenses from every total and chart.")

scoped = data[data["department"].isin(picked or departments)]
view = scoped[~scoped["is_anomaly"]] if exclude else scoped

# ---- KPI tiles ------------------------------------------------------------
totals = period_totals(view, as_of, mode)
underlying = period_totals(scoped[~scoped["is_anomaly"]], as_of, mode)
cur, prior = totals["current"], totals["prior"]
in_period = scoped[cur.mask(scoped["date"]) & scoped["is_anomaly"]]

k1, k2, k3, k4 = st.columns(4, border=True)
k1.metric(f"Spend · {period_label.lower()}", money(totals["current_total"]),
          delta=f"{pct(totals['change_pct'])} vs last year", delta_color="inverse",
          help=cur.label())
k2.metric("Same period last year", money(totals["prior_total"]), help=prior.label())
k3.metric("Underlying change", pct(underlying["change_pct"]),
          help="Change vs last year with flagged anomalies removed from both periods.")
k4.metric("Anomalies this period", f"{len(in_period)} · {money(in_period['amount'].sum(), short=True)}",
          help="Expenses far above normal for their category. See the table below.")
st.caption(f"Current period {cur.label()} vs {prior.label()}."
           + (" Anomalies excluded." if exclude else ""))

# ---- Monthly trend --------------------------------------------------------
st.subheader("Monthly spend")
trend = monthly_trend(view, first, as_of)
anom = scoped[scoped["is_anomaly"]].copy()
anom["month"] = anom["date"].dt.to_period("M")

fig = go.Figure()
fig.add_vrect(x0=cur.start, x1=cur.end + pd.Timedelta(days=1), fillcolor=PERIOD_WASH,
              line_width=0, layer="below",
              annotation_text=period_label, annotation_position="top left",
              annotation_font=dict(color=INK_2, size=12))
fig.add_trace(go.Scatter(
    x=trend["month_start"], y=trend["total"], mode="lines+markers", name="Monthly spend",
    line=dict(color=SERIES, width=2), marker=dict(size=8, color=SERIES, line=dict(color="white", width=2)),
    customdata=trend[["transactions"]],
    hovertemplate="<b>%{x|%b %Y}</b><br>Spend: $%{y:,.0f}<br>%{customdata[0]} transactions<extra></extra>",
))
if not exclude and len(anom):
    flagged = trend[trend["month"].isin(anom["month"])].copy()
    flagged["items"] = flagged["month"].map(
        anom.groupby("month").apply(
            lambda g: "<br>".join(f"⚠ {r.vendor} ({r.category}): ${r.amount:,.0f}"
                                  for r in g.itertuples()), include_groups=False))
    fig.add_trace(go.Scatter(
        x=flagged["month_start"], y=flagged["total"], mode="markers", name="Contains anomaly",
        marker=dict(size=12, color=CRITICAL, symbol="diamond", line=dict(color="white", width=2)),
        customdata=flagged[["items"]],
        hovertemplate="<b>%{x|%b %Y}</b><br>Spend: $%{y:,.0f}<br>%{customdata[0]}<extra></extra>",
    ))
    fig.update_layout(showlegend=True, legend=dict(orientation="h", y=1.08, x=1, xanchor="right",
                                                   font=dict(color=INK_2)))
base_layout(fig, 360).update_layout(showlegend=not exclude and len(anom) > 0)
fig.update_yaxes(tickprefix="$", tickformat="~s", rangemode="tozero")
fig.update_xaxes(dtick="M2", tickformat="%b\n%Y")
st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

# ---- Spend by category ----------------------------------------------------
st.subheader(f"Spend by category · {period_label.lower()}")
cats = spend_by_category(view, as_of, mode).iloc[::-1]  # largest at top
labels = [f"{money(c, short=True)}  ({pct(p)} vs last year)" for c, p in zip(cats["current"], cats["change_pct"])]
bar = go.Figure(go.Bar(
    x=cats["current"], y=cats["category"], orientation="h", marker=dict(color=SERIES, cornerradius=4),
    text=labels, textposition="outside", textfont=dict(color=INK_2), cliponaxis=False,
    customdata=cats[["prior", "share"]],
    hovertemplate=("<b>%{y}</b><br>This period: $%{x:,.0f}<br>Last year: $%{customdata[0]:,.0f}"
                   "<br>Share of spend: %{customdata[1]:.0%}<extra></extra>"),
))
base_layout(bar, 320).update_layout(bargap=0.55, margin=dict(r=190))
bar.update_xaxes(showticklabels=False, gridcolor=GRID, showgrid=False, rangemode="tozero")
bar.update_yaxes(showgrid=False, ticks="", tickfont=dict(color=INK))
st.plotly_chart(bar, use_container_width=True, config={"displayModeBar": False})

# ---- Anomalies ------------------------------------------------------------
st.subheader("Anomalies: unusually high expenses")
st.caption("Flagged when an expense is far above the typical amount for its category "
           "(robust z-score > 3.5 on log amount, all 24 months). "
           "These stay in the totals unless **Exclude anomalies** is on.")
table = anom.sort_values("amount", ascending=False).assign(
    in_period=lambda d: cur.mask(d["date"]).map({True: "Yes", False: ""}))
st.dataframe(
    table[["date", "vendor", "category", "department", "amount", "category_median", "times_median", "in_period"]],
    hide_index=True, use_container_width=True,
    column_config={
        "date": st.column_config.DateColumn("Date", format="MMM D, YYYY"),
        "vendor": "Vendor", "category": "Category", "department": "Department",
        "amount": st.column_config.NumberColumn("Amount", format="dollar"),
        "category_median": st.column_config.NumberColumn("Typical for category", format="dollar",
                                                         help="Median expense in this category"),
        "times_median": st.column_config.NumberColumn("× typical", format="%.0f×"),
        "in_period": st.column_config.TextColumn(f"In {period_label.lower()}"),
    },
)

# ---- Table view & data notes ----------------------------------------------
with st.expander("Monthly spend as a table"):
    st.dataframe(trend.assign(month=trend["month"].astype(str))[["month", "total", "transactions"]],
                 hide_index=True, use_container_width=True,
                 column_config={"month": "Month",
                                "total": st.column_config.NumberColumn("Spend", format="dollar"),
                                "transactions": "Transactions"})

with st.expander("Data notes: what was cleaned"):
    st.markdown(
        f"- **{report.rows_raw:,}** rows in the extract, **{report.rows_clean:,}** used.\n"
        f"- Categories: **{report.category_spellings_raw}** different spellings "
        f"(e.g. `MKTG`, `I.T.`, `  travel `) mapped to **7** categories; "
        f"{report.category_rows_remapped} rows corrected.\n"
        f"- Vendors: stray spaces trimmed on {report.vendor_rows_trimmed} rows.\n"
        f"- **{len(report.dropped)}** rows excluded because the date or amount is missing:"
    )
    st.dataframe(report.dropped, hide_index=True, use_container_width=True)
    if report.unmapped_categories:
        st.warning(f"Unrecognised categories (shown as Uncategorized): {report.unmapped_categories}")
