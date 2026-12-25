"""The Forecasts page (ADR 0016): read from the forecast files, first forecast only."""

from __future__ import annotations

from pathlib import Path

import pytest

import build as build_module
from scripts.forecasts import NOT_OUT, Shown, arrears_rows, forecasts_page, sales_rows
from scripts.shared.render_readme import OfflineFetcher

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="module")
def page() -> tuple[str, dict[str, str], list[str]]:
    return forecasts_page(OfflineFetcher(FIXTURES))


def test_a_later_forecast_never_replaces_the_first_one() -> None:
    published = {
        "forecasts": [
            {"published": "2026-12-17", "forecast_millions": {"2026-10": 100.0, "2026-11": 90.0}},
            {"published": "2026-12-21", "forecast_millions": {"2026-11": 95.0}},
        ]
    }
    live = {"scored": [{"month": "2026-10", "actual_millions": 104.5, "miss_pct": -4.31}]}
    rows = sales_rows(published, live, Shown())
    assert rows[0] == [
        "October 2026",
        "December 17, 2026",
        "$100 million",
        "$105 million",
        "4.3%",
    ]
    assert rows[1] == ["November 2026", "December 17, 2026", "$90 million", NOT_OUT, ""]


def test_arrears_rows_show_both_misses_and_leave_out_other_regions() -> None:
    forecasts = (
        "target_month,horizon,region,forecast_bp,persistence_bp,written_at\n"
        "2026-08,1,CA,29.24,29.05,2026-10-08T18:07:11+00:00\n"
        "2026-08,1,ATL,31.00,31.00,2026-10-08T18:07:11+00:00\n"
        "2026-10,3,CA,29.26,29.05,2026-10-08T18:07:11+00:00\n"
        "2026-09,1,CA,30.10,29.83,2026-11-02T18:07:11+00:00\n"
    )
    outcomes = "target_month,region,actual_bp\n2026-08,CA,29.83\n2026-08,ATL,31.01\n"
    rows = arrears_rows(forecasts, outcomes, Shown())
    first = ["August 2026", "October 8, 2026", "29.2", "29.1", "29.8", "0.6", "0.8"]
    assert rows[0] == first
    assert rows[1][4:] == [NOT_OUT, "", ""]
    assert len(rows) == 2


def test_the_page_says_when_a_simple_method_did_better(
    page: tuple[str, dict[str, str], list[str]],
) -> None:
    text, commits, _ = page
    assert "which is better than mine" in text
    assert "too few to call it a track record" in text
    assert set(commits) == {
        "retail-demand-forecast",
        "household-credit-stress",
        "bank-var-backtest",
        "sba-loan-losses",
    }


def test_the_built_page_has_four_parts_and_is_linked_from_the_menu(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(build_module, "SITE_DIR", tmp_path / "_site")
    monkeypatch.setattr(build_module, "BUILD_MD_DIR", tmp_path / "md")
    build_module.build(offline=True)
    html = (tmp_path / "_site" / "forecasts.html").read_text(encoding="utf-8")
    assert html.count("<table>") == 3
    assert "have been checked" in html
    home = (tmp_path / "_site" / "index.html").read_text(encoding="utf-8")
    assert '<a href="forecasts.html">Forecasts</a>' in home
