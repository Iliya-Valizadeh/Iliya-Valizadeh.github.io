# Where each number comes from

`tests/test_claims.py` reads these files and fails if the README says something else.

| README says | Source |
|---|---|
| 76% for the 20% who are looked after, 76.0% and 76.2% | `reports/final.json`: main.b and main.a |
| Tie: 0.2 points, from 0.9 below zero to 1.3 above | `reports/final.json`: main.gap, gap_low, gap_high |
| 86% for the best 20% | `reports/final.json`: best_possible |
| 4,944 customers in the final | `reports/final.json`: customers |
| XGBoost came last in practice | `reports/choose.json`: captured |
| 22,523 lines and about £402,000 of product sales counted twice | `reports/numbers.json`: doubled_lines, doubled_product_sales. With postage and fees it's £377,488, the number in the plan |
| December 2010, £1,162,687 and £760,324, 53% | `reports/numbers.json`: december_2010_added_up, december_2010 |
| 452 quiet customers, £1.02 million, 63% came back | `reports/numbers.json`: quiet_big_customers, quiet_big_sales, quiet_big_came_back |
| 21% bought again the month after | `reports/numbers.json`: back_next_month |
| 14% of product sales with no customer | `reports/numbers.json`: no_customer_share |
| Same tie without repeated lines | `reports/without_repeats.json` |
| 31 data tests | `models/models.yml` and `tests_sql/`, counted by dbt |

## Numbers my other pages show

| Claim | Value | Source |
|---|---|---|
| Share of customers looked after | 20% | `reports/headline.json#share_of_customers` |
| Share of the next six months' sales they made | 76% | `reports/headline.json#share_of_sales` |
| How much bigger December 2010 looks with the doubled days | 53% | `reports/headline.json#december_too_big` |
