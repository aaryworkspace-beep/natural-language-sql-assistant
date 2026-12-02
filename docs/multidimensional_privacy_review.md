# Multidimensional analytics privacy review

The source contains 250,000 sales and 250,000 distinct order IDs. Joining sales to products by its primary key returned 250,000 rows and distinct orders. Geography comes from the sale. This preserves the recorded location and avoids a customer join. The reader sees aggregate measures, product labels and business dimensions. IDs, individual purchases and free text remain restricted.

## Candidate assessment

Splitting every combination by all order statuses would leave 312 unsafe city/category groups, 30 state/month groups, 33 category/month groups and one state/payment group. A group failed if it contained fewer than 30 rows or fewer than 30 distinct customers. Some parent totals have exactly one unsafe child. Subtracting the published siblings from those totals could recover it. The new views therefore publish a consistent delivered-only population. The product grain combines identical product names within a category and can pool multiple catalog IDs.

| Delivered view grain | Groups | Minimum source rows | Minimum distinct customers |
| --- | ---: | ---: | ---: |
| State/category | 70 | 981 | 482 |
| City/category | 273 | 271 | 141 |
| State/month | 250 | 533 | 483 |
| Category/month | 175 | 470 | 453 |
| State/payment | 40 | 626 | 481 |
| Category/payment | 24 | 1,148 | 1,071 |
| Product name/category | 350 | 42 | 42 |
| Brand | 33 | 2,615 | 2,215 |

Every new view withholds its entire result if any populated group fails either threshold. This prevents recovery of a single withheld child by subtracting its visible siblings in that view. No groups were withheld from these delivered-only views on this snapshot. Each independently covers all 200,139 delivered orders. Other statuses are outside their scope. Existing views with per-group suppression may have incomplete totals. An empty result or absent group must never be interpreted as zero sales.

## Residual inference risk

The delivered state/category/payment intersection had a minimum of 86 rows. Of 6,825 populated city/category/month intersections, 4,083 contained fewer than 30 rows and the smallest contained three. The server publishes no such three-way breakdown. Joins between independent marginal totals cannot supply observed joint counts. Maharashtra/product and Pune/payment have no approved joint breakdown.

Exact overlapping aggregates disclose constraints on finer cells. These checks address direct subtraction of a single suppressed sibling and do not establish anonymity against arbitrary reconstruction or auxiliary data. The views are live. Comparing releases after source changes can reveal small changes even when every group passes the thresholds. Treat this as a fixed-snapshot release to the existing trusted local client. Review previous releases, group minima, complementary suppressions and overlap before changing source data or granting additional dimensions. Administrative source profiling is available in [the review script](../scripts/review_multidimensional_privacy.py).
