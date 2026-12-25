"""The Forecasts page: every public forecast next to the real number (ADR 0016).

Each number on the page is read from the forecast files the source repos write, at the
commit the build records in `sources.json`. No number is typed here.
"""

from __future__ import annotations

import csv
import io
import json
from dataclasses import dataclass, field
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from scripts.shared.render_readme import GITHUB_USER, Fetcher

RETAIL = "retail-demand-forecast"
ARREARS = "household-credit-stress"
MARKET = "bank-var-backtest"
LOSSES = "sba-loan-losses"
LOSS_FILE = "reports/public_forecasts/forecast_2026_Q4.json"
SALES_MONTHS = 4
NOT_OUT = "not out yet"


@dataclass
class Shown:
    """Formats numbers and remembers each one, so check_numbers.py can match them."""

    values: list[str] = field(default_factory=list)

    def num(self, value: Any, places: int = 0) -> str:
        step = Decimal(1).scaleb(-places)
        text = f"{Decimal(str(value)).quantize(step, ROUND_HALF_UP):,}"
        self.values.append(text)
        return text

    def day(self, stamp: str) -> str:
        day = date.fromisoformat(stamp[:10])
        return f"{day:%B} {self.num(day.day)}, {day.year}"


def month_name(month: str) -> str:
    return date.fromisoformat(f"{month}-01").strftime("%B %Y")


def table(head: list[str], rows: list[list[str]]) -> str:
    lines = [head, ["---"] * len(head), *rows]
    return "\n".join("| " + " | ".join(cells) + " |" for cells in lines)


def link(text: str, repo: str, path: str = "") -> str:
    return f"[{text}](https://github.com/{GITHUB_USER}/{repo}{path})"


def sales_rows(published: Any, live: Any, shown: Shown) -> list[list[str]]:
    """The first forecast posted for each month, with its real number once it is out."""
    first: dict[str, tuple[str, float]] = {}
    for entry in published["forecasts"]:
        for month, value in entry["forecast_millions"].items():
            first.setdefault(month, (entry["published"], value))
    real = {row["month"]: row for row in live["scored"]}
    kept = sorted(set(list(first)[:SALES_MONTHS]) | (set(first) & set(real)))
    rows = []
    for month in kept:
        posted, value = first[month]
        row = [month_name(month), shown.day(posted), f"${shown.num(value)} million"]
        if month in real:
            actual = f"${shown.num(real[month]['actual_millions'])} million"
            row += [actual, f"{shown.num(abs(real[month]['miss_pct']), 1)}%"]
        else:
            row += [NOT_OUT, ""]
        rows.append(row)
    return rows


def arrears_rows(forecasts: str, outcomes: str, shown: Shown) -> list[list[str]]:
    """Canada, one month ahead: my forecast, a repeat of last month, and both misses."""
    real = {
        row["target_month"]: Decimal(row["actual_bp"])
        for row in csv.DictReader(io.StringIO(outcomes))
        if row["region"] == "CA"
    }
    rows = []
    for row in csv.DictReader(io.StringIO(forecasts)):
        if row["region"] != "CA" or row["horizon"] != "1":
            continue
        month = row["target_month"]
        mine, repeat = Decimal(row["forecast_bp"]), Decimal(row["persistence_bp"])
        cells = [month_name(month), shown.day(row["written_at"])]
        cells += [shown.num(mine, 1), shown.num(repeat, 1)]
        if month in real:
            actual = real[month]
            cells += [shown.num(actual, 1), shown.num(abs(actual - mine), 1)]
            cells.append(shown.num(abs(actual - repeat), 1))
        else:
            cells += [NOT_OUT, "", ""]
        rows.append(cells)
    return rows


def loss_rows(losses: Any, shown: Shown) -> list[list[str]]:
    return [
        [
            name.capitalize(),
            f"{shown.num(row['model'], 2)}%",
            f"{shown.num(row['average_of_last_four'], 2)}%",
            NOT_OUT,
        ]
        for name, row in losses["yearly_loss_rate_pct"].items()
    ]


def forecasts_page(fetcher: Fetcher) -> tuple[str, dict[str, str], list[str]]:
    """The page as Markdown, the commits it was read from, and every number on it."""
    commits = {repo: fetcher.commit(repo) for repo in (RETAIL, ARREARS, MARKET, LOSSES)}

    def text(repo: str, file: str) -> str:
        return fetcher.read(repo, commits[repo], file)

    def data(repo: str, file: str) -> Any:
        return json.loads(text(repo, file))

    shown = Shown()
    live = data(RETAIL, "live_check.json")
    every = data(RETAIL, "live_scores.json")
    arrears = data(ARREARS, "reports/ledger_score.json")["by_horizon"]["h1"]
    market = data(MARKET, "reports/live/score.json")
    limits = list(csv.DictReader(io.StringIO(text(MARKET, "reports/live/forecasts.csv"))))
    losses = data(LOSSES, LOSS_FILE)
    checked = len(live["scored"]) + arrears["scored_rows"] + market["scored"]

    sales = sales_rows(data(RETAIL, "published_forecasts.json"), live, shown)
    behind = arrears_rows(
        text(ARREARS, "ledger/forecasts.csv"), text(ARREARS, "ledger/outcomes.csv"), shown
    )
    miss = {name: shown.num(value, 2) for name, value in arrears["mae_bp"].items()}
    gap = arrears["mae_bp"]["arx"] - arrears["mae_bp"]["ar1"]
    verdict = "which is better than mine" if gap > 0 else "so mine is ahead for now"
    parts = [
        "I post each number before the official one comes out. Then the real number goes "
        "next to it, good or bad. I never change a forecast after it is posted, and the "
        "history on GitHub shows the dates.",
        f"So far {shown.num(checked)} have been checked. That is too few to call it a track "
        "record. I add the real numbers as they come out.",
        "## Home improvement store sales in Canada",
        table(["Month", "Posted", "My forecast", "Real number", "Miss"], sales),
        "I use the same month last year, because it beat my models for these stores. I also "
        f"posted {shown.num(every['forecasts_published'])} forecasts for "
        f"{shown.num(every['series_published'])} store and province series. So far "
        f"{shown.num(every['forecasts_scored'])} of them can be checked. "
        + link("See the project", RETAIL),
        "## Canadians behind on their mortgage",
        table(
            [
                "Month",
                "Posted",
                "My forecast",
                "Same as last month",
                "Real number",
                "My miss",
                "Its miss",
            ],
            behind,
        ),
        "This counts mortgages three months or more behind, out of every ten thousand. Across "
        f"all {shown.num(arrears['scored_rows'])} regional forecasts checked, my average miss "
        f"is {miss['arx']}. Repeating last month misses by {miss['persistence']}. A very "
        f"simple trend model misses by {miss['ar1']}, {verdict}. "
        + link("See the project", ARREARS),
        "## The most a market portfolio should lose in a day",
        "Every weekday evening I post a loss limit for the next trading day. It should be "
        "broken about one day in a hundred.",
        f"By {shown.day(limits[-1]['data_through'])} I had posted "
        f"{shown.num(market['published'])} limits. {shown.num(market['scored'])} could be "
        f"checked and {shown.num(market['beaten'])} were broken. A fair test needs about a "
        "year of days. " + link("See every day", MARKET, "/tree/main/reports/live"),
        "## Loans that US banks give up on",
        table(
            ["Last quarter of 2026", "My forecast", "Average of the last year", "Real number"],
            loss_rows(losses, shown),
        ),
        "This is the share of loans written off, percent a year. I posted it on "
        f"{shown.day(losses['published_utc'])}. The Federal Reserve publishes the real "
        "numbers in the new year. " + link("See the project", LOSSES),
        "None of this is investment advice.",
    ]
    return "\n\n".join(parts), commits, shown.values
