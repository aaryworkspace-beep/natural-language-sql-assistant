# Indian e-commerce database validation

Generated: 2026-12-01 12:52:13 UTC

Currency is not specified in the supplied dataset files. Values are reported in source units.

## Row counts and primary keys

| Table | Processed rows | Expected | Database | Duplicate primary keys |
| --- | ---: | ---: | ---: | ---: |
| customers | 40,000 | 40,000 | 40,000 | 0 |
| products | 2,000 | 2,000 | 2,000 | 0 |
| sales | 250,000 | 250,000 | 250,000 | 0 |

## Foreign keys

| Relationship | Unmatched rows |
| --- | ---: |
| sales.Customer_ID → customers.Customer_ID | 0 |
| sales.Product_ID → products.Product_ID | 0 |

Declared foreign key constraints: `fk_indian_sales_customer`, `fk_indian_sales_product`.

## Null counts

| Table | Column | Source blanks | SQL NULL |
| --- | --- | ---: | ---: |
| sales | Coupon_Code | 199,815 | 199,815 |
| sales | Rating | 129,970 | 129,970 |
| sales | Review_Text | 129,970 | 129,970 |

All other inspected columns had zero source blanks and SQL NULLs.

## Indexes and constraints

| Table | Index | Unique | Columns |
| --- | --- | --- | --- |
| customers | idx_customer_city | no | City |
| customers | idx_customer_geography | no | State, City |
| customers | idx_customer_pincode | no | Pincode |
| customers | idx_customer_registration | no | Registration_Date |
| customers | idx_customer_tier | no | Customer_Tier |
| customers | PRIMARY | yes | Customer_ID |
| products | idx_product_brand | no | Brand |
| products | idx_product_category | no | Category |
| products | idx_product_price | no | Selling_Price |
| products | PRIMARY | yes | Product_ID |
| sales | fk_indian_sales_customer | no | Customer_ID |
| sales | fk_indian_sales_product | no | Product_ID |
| sales | idx_sales_amount | no | Total_Amount |
| sales | idx_sales_city | no | City |
| sales | idx_sales_date | no | Order_Date |
| sales | idx_sales_delivery | no | Delivery_Date |
| sales | idx_sales_geography | no | State, City |
| sales | idx_sales_payment | no | Payment_Mode |
| sales | idx_sales_status | no | Order_Status |
| sales | PRIMARY | yes | Order_ID |

## Sample queries

### Sales joined to customers and products

```sql
SELECT COUNT(*) AS joined_rows, SUM(s.Total_Amount) AS total_amount FROM sales s JOIN customers c ON s.Customer_ID=c.Customer_ID JOIN products p ON s.Product_ID=p.Product_ID;
```

| joined_rows | total_amount |
| --- | --- |
| 250000 | 5930693254.30 |

### Sales by payment mode

```sql
SELECT Payment_Mode, COUNT(*) AS orders FROM sales GROUP BY Payment_Mode ORDER BY orders DESC;
```

| Payment_Mode | orders |
| --- | --- |
| UPI | 128474 |
| COD | 82093 |
| Debit Card | 28856 |
| Credit Card | 10577 |

### Source total amount range

```sql
SELECT MIN(Total_Amount), MAX(Total_Amount), SUM(Total_Amount < 0) FROM sales;
```

| MIN(Total_Amount) | MAX(Total_Amount) | SUM(Total_Amount < 0) |
| --- | --- | --- |
| -21.56 | 410919.99 | 5 |

NULL ratings: 129,970; zero ratings: 0. Negative total amounts retained from the source: 5.

## Cleaning

All source records were retained. Blank coupon codes, ratings and review text are imported as SQL NULL. Dates, times, numeric formats, primary keys and source foreign-key matches were validated before import. Original IDs and source numeric values were preserved.

Validation issues: none detected.
