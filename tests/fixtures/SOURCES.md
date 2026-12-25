# Where the offline fixtures came from

Per docs/decisions/0002-where-each-number-comes-from.md. Each fixture file is an
exact copy of that repo's file at the commit named here, on its `main` branch. To
refresh a fixture, copy the file again from a newer commit and update the commit
here; nothing else in the tests needs to change unless the file's shape changed too.

- `credit-risk-scorecard` at `eaf3c60616838b2989b624cd7f5453a9a786694e`: `reports/metrics.json`, `reports/gender_check.json`, `reports/weighting_check.json`, `reports/v2_final.json`, `reports/full_final.json` and `CLAIMS.md`
- `bank-filings-rag` at `0ed6c60b1ae90eec73b660c3116e2da48e80e913`: `CLAIMS.md`, `reports/metrics.json`, `reports/retrieval_test_v2.json`, `reports/question_counts.json`, `reports/router_test.json`
- `second-look` at `09792d4eb2516ff41600fc732f569edcba776729`: `reports/metrics.json` and `CLAIMS.md`
- `nyc-rideshare-congestion` at `d6da0151ac460ec00804722d441d2d0e098a821d`: `reports/load_summary.json`, `reports/extended.json` and `CLAIMS.md`
- `bank-var-backtest` at `23adb83c694354445bbb579821ae4776ed6ae15a`: `reports/multi_asset.json`, `reports/agent_test.json`, `reports/options_book.json`, `reports/desk.json`, `reports/study/summary.json` and `CLAIMS.md`
- `pillar3-pd-backtest` at `46884be0dbb3d61700f89510f717cfbf1dde3719`: `reports/backtest_summary.json`, `reports/wholesale_summary.json` and `CLAIMS.md`
- `loan-vintage-monitor` at `c361773f8112b3b1547e12c74adeb8c2bc8bb3e0`: `reports/metrics.json` and `CLAIMS.md`
- `sba-loan-losses` at `2534103ed7caf2511a18573e8fced11213631b48` (`master`): `CLAIMS.md`
- `retail-demand-forecast` at `0ed979d2b5b2e94f9f5b0dfe835806345d67a219`: `live_check.json`, `results_global.json` and `CLAIMS.md`
- `promo-uplift` at `ef5b802ed77686da6343c2d7ae010ebd27814ab0`: `reports/headline.json` and `CLAIMS.md`
- `customer-value` at `a4ba6bbb42e71d1440e6073afd0c3680b32c32aa`: `reports/headline.json` and `CLAIMS.md`
- `retail-search-ranking` at `0ebe335afed491e03fca97f831b4a4579ab9eaf8`: `reports/headline.json` and `CLAIMS.md`
- `household-credit-stress` at `06635bc8c5bec1d7ddd4996369fd11fef620f69a`: `ledger/forecasts.csv`, `ledger/outcomes.csv` and `reports/ledger_score.json`

The Forecasts page (ADR 0016) also reads these files. They were copied on December 24, 2026
from newer commits than the lines above:

- bank-var-backtest `reports/live/score.json` and `reports/live/forecasts.csv` at `c38c4a14728c`
- retail-demand-forecast `published_forecasts.json` and `live_scores.json` at `0df952bac97b`
- sba-loan-losses `reports/public_forecasts/forecast_2026_Q4.json` at `eea21007f3b4`

`projects.toml` uses every project above except `household-credit-stress`, which only the
Forecasts page reads. `ds-project-standard` and `.github` have no fixture, because the site
reads no numbers from them.
