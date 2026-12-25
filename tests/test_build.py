"""Tests for build.py: the home page assembles correctly, and the site is inert.

Per docs/decisions/0001 and 0004: no placeholder is left unfilled, the verification
file is copied byte for byte, and static/ is copied unchanged.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

import build as build_module

ROOT = Path(__file__).resolve().parent.parent
VERIFICATION_HASH = "6aeaef4372c8319c6cb681646cad909eac9f38c37143c932edf74a4688cd57ef"


@pytest.fixture()
def built_site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    site_dir = tmp_path / "_site"
    build_md_dir = tmp_path / "_build" / "md"
    monkeypatch.setattr(build_module, "SITE_DIR", site_dir)
    monkeypatch.setattr(build_module, "BUILD_MD_DIR", build_md_dir)
    build_module.build(offline=True)
    return site_dir


def test_home_page_has_no_unfilled_placeholder(built_site: Path) -> None:
    html = (built_site / "index.html").read_text(encoding="utf-8")
    assert "{{" not in html
    assert "}}" not in html


@pytest.mark.parametrize(
    ("page", "sections"),
    [
        ("index.html", ("intro", "projects", "other-projects", "about", "contact")),
        ("about.html", ("about", "contact")),
    ],
)
def test_each_page_has_its_sections(built_site: Path, page: str, sections: tuple[str, ...]) -> None:
    html = (built_site / page).read_text(encoding="utf-8")
    for section_id in sections:
        assert html.count(f'<section id="{section_id}">') == 1
    assert "{{" not in html


def test_verification_file_is_copied_byte_for_byte(built_site: Path) -> None:
    data = (built_site / "googleb968c9a0c91c49c6.html").read_bytes()
    assert hashlib.sha256(data).hexdigest() == VERIFICATION_HASH
    # And matches the copy still at the repo root, per ADR 0006.
    root_data = (ROOT / "googleb968c9a0c91c49c6.html").read_bytes()
    assert data == root_data


def test_static_is_copied(built_site: Path) -> None:
    assert (built_site / "static" / "style.css").is_file()
    for chart in (
        "bank-filings-rag-hit-at-5.png",
        "bank-var-backtest-options-book.png",
        "credit-risk-scorecard-calibration.png",
    ):
        assert (built_site / "static" / "charts" / chart).is_file()
    built_css = (built_site / "static" / "style.css").read_text(encoding="utf-8")
    source_css = (ROOT / "static" / "style.css").read_text(encoding="utf-8")
    assert built_css == source_css


def test_sources_json_records_a_commit_per_metrics_bearing_repo(built_site: Path) -> None:
    sources = json.loads((built_site / "sources.json").read_text(encoding="utf-8"))
    assert sources == {
        "retail-demand-forecast": "0ed979d2b5b2e94f9f5b0dfe835806345d67a219",
        "credit-risk-scorecard": "eaf3c60616838b2989b624cd7f5453a9a786694e",
        "bank-filings-rag": "0ed6c60b1ae90eec73b660c3116e2da48e80e913",
        "second-look": "09792d4eb2516ff41600fc732f569edcba776729",
        "nyc-rideshare-congestion": "d6da0151ac460ec00804722d441d2d0e098a821d",
        "bank-var-backtest": "23adb83c694354445bbb579821ae4776ed6ae15a",
        "pillar3-pd-backtest": "46884be0dbb3d61700f89510f717cfbf1dde3719",
        "loan-vintage-monitor": "c361773f8112b3b1547e12c74adeb8c2bc8bb3e0",
        "sba-loan-losses": "2534103ed7caf2511a18573e8fced11213631b48",
        "retail-search-ranking": "0ebe335afed491e03fca97f831b4a4579ab9eaf8",
        "promo-uplift": "ef5b802ed77686da6343c2d7ae010ebd27814ab0",
        "customer-value": "a4ba6bbb42e71d1440e6073afd0c3680b32c32aa",
        "household-credit-stress": "06635bc8c5bec1d7ddd4996369fd11fef620f69a",
    }


def test_pages_load_no_script_and_no_outside_font(built_site: Path) -> None:
    # ADR 0015: plain pages, system fonts, no script and no third-party font host.
    for path in built_site.rglob("*.html"):
        html = path.read_text(encoding="utf-8")
        assert "<script" not in html, path
        assert "fonts.googleapis" not in html, path


def test_unknown_placeholder_fails_the_build() -> None:
    with pytest.raises(build_module.BuildError):
        build_module.render_template("{{ nope }}", {})


def test_known_placeholder_is_filled() -> None:
    out = build_module.render_template("<p>{{ x }}</p>", {"x": "<b>hi</b>"})
    assert out == "<p><b>hi</b></p>"
