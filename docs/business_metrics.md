# Business metrics and benchmark conventions

The benchmark uses the actual `indian_ecommerce_db` schema and source values. The CSVs and their local documentation do not establish a currency: monetary results are in unspecified source currency units, not assumed INR. Queries use the source `Order_Date`; there is no timezone information.

- An **order** is one `sales` row with a unique `Order_ID`. A **delivered order** is a row where `Order_Status = 'Delivered'`. This is a benchmark definition of completed, not proof of settlement. A **cancelled order** has `Order_Status = 'Cancelled'`; a **returned order** has `Order_Status = 'Returned'`. Other statuses are `Processing` and `Shipped`.
- **Gross order value** is `SUM(Order_Value)` for the stated population, before coupon discount and shipping. **Delivered net sales** is `SUM(Total_Amount)` for delivered orders only. `Total_Amount` is the source total, including shipping and coupon discount. It is not verified accounting revenue or cash collected; it preserves negative values and excludes returned and cancelled records by status. Each question states when it uses a different population.
- **Delivered average order value** is the mean `Total_Amount` over delivered orders. Product and category delivered net sales allocate the entire sale total to the product named on that sale, including shipping and discounts. State and city use fields on `sales`, not the current customer location.
- **Repeat customers** have at least two delivered orders. Inter-order intervals use ordered dates and can be zero days; timestamps are ordered by date, time and ID. Customer tier comes from `customers`, and age group segmentation uses the value recorded in `sales`.
- Coupon usage requires `Coupon_Code IS NOT NULL`; missing coupon codes are not a coupon category. Average rating excludes `NULL` ratings; a missing review is not a negative review. `products.Avg_Rating` is a separate source summary, not a replacement for order ratings.
- Delivery duration is `DATEDIFF(Delivery_Date, Order_Date)` for delivered rows only. This is a recorded calendar-day interval, not an on-time delivery rate: there is no promised delivery date or carrier event history. Returned status indicates an order status, not a confirmed return date or refund.
- Inventory is the recorded `products.Stock_Quantity` snapshot; no stock history or inventory movement is available. No availability threshold is assumed.

## Negative totals

Five orders have a negative `Total_Amount`. Each uses `DIWALI100`, and each recorded total equals `Order_Value + Shipping_Cost - Coupon_Discount`. Four have status `Delivered` and one `Cancelled`; these are preserved source anomalies, not automatically treated as refunds or corrected. Query Q36 reports all five without customer personal information. Delivered metrics include the four delivered negatives.

## Reproducing the benchmark

Run `MYSQL_USER=... MYSQL_PASSWORD=... ./.venv/bin/python scripts/test_business_queries.py` with host and port optionally supplied through the environment or `.env`. The script executes the SQL in one consistent, read-only transaction and compares ordered, complete results with `tests/fixtures/sql_benchmark.json`. Decimal values are serialized as strings to preserve precision. Queries have explicit ordering for multirow output; ranking has deterministic tie-breakers. Expected results are a snapshot of this database version and should not be refreshed merely to hide unexpected data or query changes. If the dataset intentionally changes, review the old fixture and changes before creating a replacement baseline.

The legacy fixture and report contain individual synthetic identifiers and stay local. To initialize that optional baseline after import, run the script once with `--capture` using the provisioning environment. The public MCP benchmark has its own aggregate-only fixture.
