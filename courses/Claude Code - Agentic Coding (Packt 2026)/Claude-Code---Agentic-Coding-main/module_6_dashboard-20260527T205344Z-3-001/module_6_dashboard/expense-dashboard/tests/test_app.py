"""Smoke test: the app renders without exceptions under each control combination."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "src" / "app.py")


@pytest.mark.parametrize("period", ["Year to date", "Last 12 months"])
@pytest.mark.parametrize("exclude", [False, True])
def test_app_renders(period, exclude):
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.radio[0].set_value(period)
    at.toggle[0].set_value(exclude)
    at.run()
    assert not at.exception
    metrics = {m.label: m.value for m in at.metric}
    assert len(metrics) == 4
    assert any(v.startswith("$") for v in metrics.values())


def test_department_filter_changes_totals():
    at = AppTest.from_file(APP, default_timeout=30).run()
    all_depts = at.metric[0].value
    at.multiselect[0].set_value(["HR"]).run()
    assert not at.exception
    assert at.metric[0].value != all_depts
