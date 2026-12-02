# Privacy-compatible SQL benchmark

Executed: 2026-12-01 14:13:04 UTC

40/40 passed; 0 failed. Full results, SQL and questions are in `tests/fixtures/privacy_sql_benchmark.json`.

Queries run through the MCP execution layer against delivered-only aggregate views. Snapshot matching verifies reproducibility, not independent proof of business correctness. Times include database execution and result fetching.

| ID | Difficulty | Result | Time ms | Question |
| --- | --- | --- | ---: | --- |
| P01 | Easy | PASS | 1226.91 | How many delivered orders are represented by state and category? |
| P02 | Easy | PASS | 1160.24 | What is the delivered net sales total by state and category? |
| P03 | Easy | PASS | 677.06 | Which category has the highest delivered net sales in Haryana? |
| P04 | Easy | PASS | 669.89 | Which five categories have the most delivered units in Haryana? |
| P05 | Easy | PASS | 677.87 | Which five states have the highest delivered electronics net sales? |
| P06 | Easy | PASS | 1269.08 | Which city and category combinations have the most delivered orders? |
| P07 | Easy | PASS | 606.63 | What is the delivered net sales by category in Pune? |
| P08 | Easy | PASS | 613.52 | Which category had the most delivered orders in Chennai? |
| P09 | Easy | PASS | 933.10 | Which brand generated the highest delivered net sales? |
| P10 | Easy | PASS | 938.26 | Which five brands sold the most delivered units? |
| P11 | Easy | PASS | 1147.57 | Which five product names have the highest delivered sales nationally? |
| P12 | Easy | PASS | 1082.42 | Which five product names sold the most delivered units nationally? |
| P13 | Medium | PASS | 550.79 | How many delivered orders and net sales are recorded by state for UPI? |
| P14 | Medium | PASS | 414.82 | What payment methods were used for delivered orders in Maharashtra? |
| P15 | Medium | PASS | 688.42 | Which payment modes are most popular for delivered Electronics orders? |
| P16 | Medium | PASS | 643.47 | Which categories have the most delivered debit card orders? |
| P17 | Medium | PASS | 444.02 | Which five months had the largest delivered net sales in Haryana? |
| P18 | Medium | PASS | 444.02 | What are Haryana delivered sales by year? |
| P19 | Medium | PASS | 724.59 | What were the five highest delivered sales months for Electronics? |
| P20 | Medium | PASS | 1494.13 | What are annual delivered sales for each category in 2025? |
| P21 | Medium | PASS | 1512.44 | Which five state and category combinations have the highest delivered sales? |
| P22 | Medium | PASS | 1325.86 | Which five city and category combinations have the highest delivered sales? |
| P23 | Medium | PASS | 1244.60 | Which five states have the highest delivered sales across categories? |
| P24 | Medium | PASS | 1263.91 | What are the delivered order totals per category across states? |
| P25 | Medium | PASS | 1210.43 | How many delivered units were sold per category nationally? |
| P26 | Medium | PASS | 970.92 | Which five brands had the most delivered orders? |
| P27 | Medium | PASS | 675.79 | What is the delivered average order amount by category in Haryana? |
| P28 | Medium | PASS | 760.83 | Which five state and payment combinations have the most delivered orders? |
| P29 | Medium | PASS | 813.86 | How many delivered orders were placed in each year across states? |
| P30 | Medium | PASS | 1169.34 | What is the national delivered total and units by product category from product name aggregates? |
| P31 | Advanced | PASS | 1370.86 | Which category has the highest positive month-over-month delivered net sales growth? |
| P32 | Advanced | PASS | 1257.37 | Which three categories rank highest by delivered net sales in each state? |
| P33 | Advanced | PASS | 1153.08 | Which three brands contribute the largest share of delivered net sales? |
| P34 | Advanced | PASS | 521.88 | What is the change in monthly Haryana delivered sales in the first five recorded months? |
| P35 | Advanced | PASS | 1202.49 | Which five category and payment combinations have the highest delivered average order amount? |
| P36 | Advanced | PASS | 1285.38 | Which five cities have the largest delivered order totals across categories? |
| P37 | Advanced | PASS | 1821.16 | Which categories have above-average delivered net sales across categories? |
| P38 | Advanced | PASS | 627.66 | Which five product names contribute most delivered net sales within Electronics? |
| P39 | Advanced | PASS | 1068.72 | Which state had the largest increase in delivered net sales from 2024 to 2025? |
| P40 | Advanced | PASS | 2423.41 | Which five cities have the highest share of delivered state category sales in Electronics? |

## P03: Which category has the highest delivered net sales in Haryana?

| category | total_amount | order_count |
| --- | --- | --- |
| Electronics | 432427586.80 | 6829 |

## P09: Which brand generated the highest delivered net sales?

| brand | total_amount | order_count |
| --- | --- | --- |
| HP | 754932335.37 | 10744 |

## P31: Which category has the highest positive month-over-month delivered net sales growth?

| category | order_month | total_amount | previous_amount | growth_pct |
| --- | --- | --- | --- | --- |
| Beauty | 2024-07 | 1290681.26 | 1047658.82 | 23.20 |
