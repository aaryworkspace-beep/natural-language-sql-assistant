# Database validation report

Generated: 2026-12-01 10:10:02 UTC

## Row counts and duplicates

| Table | Processed rows | Database rows | Duplicate source records | Primary key duplicates |
| --- | ---: | ---: | ---: | ---: |
| customers | 99,441 | 99,441 | 0 | 0 |
| sellers | 3,095 | 3,095 | 0 | 0 |
| product_category_translation | 71 | 71 | 0 | 0 |
| products | 32,951 | 32,951 | 0 | 0 |
| orders | 99,441 | 99,441 | 0 | 0 |
| order_items | 112,650 | 112,650 | 0 | 0 |
| order_payments | 103,886 | 103,886 | 0 | 0 |
| order_reviews | 99,224 | 99,224 | 0 | 0 |
| geolocation | 738,332 | 738,332 | 0 | 0 |

## Foreign key integrity

| Relationship | Unmatched rows |
| --- | ---: |
| orders.customer_id → customers.customer_id | 0 |
| order_items.order_id → orders.order_id | 0 |
| order_items.product_id → products.product_id | 0 |
| order_items.seller_id → sellers.seller_id | 0 |
| order_payments.order_id → orders.order_id | 0 |
| order_reviews.order_id → orders.order_id | 0 |

## Missing values

| Table | Column | SQL NULL count |
| --- | --- | ---: |
| products | product_category_name | 610 |
| products | product_name_lenght | 610 |
| products | product_description_lenght | 610 |
| products | product_photos_qty | 610 |
| products | product_weight_g | 2 |
| products | product_length_cm | 2 |
| products | product_height_cm | 2 |
| products | product_width_cm | 2 |
| orders | order_approved_at | 160 |
| orders | order_delivered_carrier_date | 1,783 |
| orders | order_delivered_customer_date | 2,965 |
| order_reviews | review_comment_title | 87,656 |
| order_reviews | review_comment_message | 58,247 |

## Monetary values (BRL)

| Field | Minimum | Maximum | Negative values |
| --- | ---: | ---: | ---: |
| order_items.price | 0.85 | 6735.00 | 0 |
| order_items.freight_value | 0.00 | 409.68 | 0 |
| order_payments.payment_value | 0.00 | 13664.08 | 0 |

## Order statuses

| Status | Orders |
| --- | ---: |
| delivered | 96,478 |
| shipped | 1,107 |
| canceled | 625 |
| unavailable | 609 |
| invoiced | 314 |
| processing | 301 |
| created | 5 |
| approved | 2 |

## Timestamp ranges

| Field | Earliest | Latest |
| --- | --- | --- |
| orders.order_purchase_timestamp | 2016-09-04 21:15:19 | 2018-10-17 17:30:18 |
| orders.order_approved_at | 2016-09-15 12:16:38 | 2018-09-03 17:40:06 |
| orders.order_delivered_carrier_date | 2016-10-08 10:34:01 | 2018-09-11 19:48:28 |
| orders.order_delivered_customer_date | 2016-10-11 13:46:32 | 2018-10-17 13:22:46 |
| orders.order_estimated_delivery_date | 2016-09-30 00:00:00 | 2018-11-12 00:00:00 |
| order_items.shipping_limit_date | 2016-09-19 00:15:34 | 2020-04-09 22:35:08 |
| order_reviews.review_creation_date | 2016-10-02 00:00:00 | 2018-08-31 00:00:00 |
| order_reviews.review_answer_timestamp | 2016-10-07 18:32:28 | 2018-10-29 12:27:35 |

## Sample JOIN checks

```sql
SELECT COUNT(*), COALESCE(SUM(i.price), 0)
FROM orders o JOIN order_items i ON o.order_id = i.order_id
JOIN customers c ON o.customer_id = c.customer_id;
```
Result: 112,650 item rows; total item price BRL 13591643.70.

```sql
SELECT COUNT(*) FROM order_items i
JOIN products p ON i.product_id = p.product_id
JOIN sellers s ON i.seller_id = s.seller_id;
```
Result: 112,650 rows.

## Cleaning and import

The import committed in one transaction after confirming the target tables were empty. Raw CSV files were not changed. Empty fields are represented as SQL NULL; ZIP prefixes are padded to five digits. Geolocation duplicates were removed before import.

| Table | Raw rows | Processed rows | Duplicates removed | ZIP values padded |
| --- | ---: | ---: | ---: | ---: |
| customers | 99,441 | 99,441 | 0 | 0 |
| sellers | 3,095 | 3,095 | 0 | 0 |
| product_category_translation | 71 | 71 | 0 | 0 |
| products | 32,951 | 32,951 | 0 | 0 |
| orders | 99,441 | 99,441 | 0 | 0 |
| order_items | 112,650 | 112,650 | 0 | 0 |
| order_payments | 103,886 | 103,886 | 0 | 0 |
| order_reviews | 99,224 | 99,224 | 0 | 0 |
| geolocation | 1,000,163 | 738,332 | 261,831 | 0 |

Untranslated categories (product rows): {'portateis_cozinha_e_preparadores_de_alimentos': 10, 'pc_gamer': 3}

Validation issues: none detected.
