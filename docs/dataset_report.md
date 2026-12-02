# Olist Dataset Inspection Report

Generated: 2026-12-01 09:54:32 UTC

Inspected directory: `data/raw`

## Summary

| File | Rows | Columns |
| --- | --- | --- |
| olist_customers_dataset.csv | 99441 | 5 |
| olist_geolocation_dataset.csv | 1000163 | 5 |
| olist_order_items_dataset.csv | 112650 | 7 |
| olist_order_payments_dataset.csv | 103886 | 5 |
| olist_order_reviews_dataset.csv | 99224 | 7 |
| olist_orders_dataset.csv | 99441 | 8 |
| olist_products_dataset.csv | 32951 | 9 |
| olist_sellers_dataset.csv | 3095 | 4 |
| product_category_name_translation.csv | 71 | 2 |

## olist_customers_dataset.csv

- Total rows: 99,441
- Total columns: 5
- Duplicate records: 0

### Columns, data types, and missing values

| Column | Data type | Missing values | Missing % |
| --- | --- | --- | --- |
| customer_id | str | 0 | 0.00% |
| customer_unique_id | str | 0 | 0.00% |
| customer_zip_code_prefix | int64 | 0 | 0.00% |
| customer_city | str | 0 | 0.00% |
| customer_state | str | 0 | 0.00% |

### Potential primary keys

- `customer_id`

## olist_geolocation_dataset.csv

- Total rows: 1,000,163
- Total columns: 5
- Duplicate records: 261,831

### Columns, data types, and missing values

| Column | Data type | Missing values | Missing % |
| --- | --- | --- | --- |
| geolocation_zip_code_prefix | int64 | 0 | 0.00% |
| geolocation_lat | float64 | 0 | 0.00% |
| geolocation_lng | float64 | 0 | 0.00% |
| geolocation_city | str | 0 | 0.00% |
| geolocation_state | str | 0 | 0.00% |

### Potential primary keys

- No single-column candidate found (a composite key may be required).

## olist_order_items_dataset.csv

- Total rows: 112,650
- Total columns: 7
- Duplicate records: 0

### Columns, data types, and missing values

| Column | Data type | Missing values | Missing % |
| --- | --- | --- | --- |
| order_id | str | 0 | 0.00% |
| order_item_id | int64 | 0 | 0.00% |
| product_id | str | 0 | 0.00% |
| seller_id | str | 0 | 0.00% |
| shipping_limit_date | str | 0 | 0.00% |
| price | float64 | 0 | 0.00% |
| freight_value | float64 | 0 | 0.00% |

### Potential primary keys

- No single-column candidate found (a composite key may be required).

## olist_order_payments_dataset.csv

- Total rows: 103,886
- Total columns: 5
- Duplicate records: 0

### Columns, data types, and missing values

| Column | Data type | Missing values | Missing % |
| --- | --- | --- | --- |
| order_id | str | 0 | 0.00% |
| payment_sequential | int64 | 0 | 0.00% |
| payment_type | str | 0 | 0.00% |
| payment_installments | int64 | 0 | 0.00% |
| payment_value | float64 | 0 | 0.00% |

### Potential primary keys

- No single-column candidate found (a composite key may be required).

## olist_order_reviews_dataset.csv

- Total rows: 99,224
- Total columns: 7
- Duplicate records: 0

### Columns, data types, and missing values

| Column | Data type | Missing values | Missing % |
| --- | --- | --- | --- |
| review_id | str | 0 | 0.00% |
| order_id | str | 0 | 0.00% |
| review_score | int64 | 0 | 0.00% |
| review_comment_title | str | 87656 | 88.34% |
| review_comment_message | str | 58247 | 58.70% |
| review_creation_date | str | 0 | 0.00% |
| review_answer_timestamp | str | 0 | 0.00% |

### Potential primary keys

- No single-column candidate found (a composite key may be required).

## olist_orders_dataset.csv

- Total rows: 99,441
- Total columns: 8
- Duplicate records: 0

### Columns, data types, and missing values

| Column | Data type | Missing values | Missing % |
| --- | --- | --- | --- |
| order_id | str | 0 | 0.00% |
| customer_id | str | 0 | 0.00% |
| order_status | str | 0 | 0.00% |
| order_purchase_timestamp | str | 0 | 0.00% |
| order_approved_at | str | 160 | 0.16% |
| order_delivered_carrier_date | str | 1783 | 1.79% |
| order_delivered_customer_date | str | 2965 | 2.98% |
| order_estimated_delivery_date | str | 0 | 0.00% |

### Potential primary keys

- `order_id`
- `customer_id`

## olist_products_dataset.csv

- Total rows: 32,951
- Total columns: 9
- Duplicate records: 0

### Columns, data types, and missing values

| Column | Data type | Missing values | Missing % |
| --- | --- | --- | --- |
| product_id | str | 0 | 0.00% |
| product_category_name | str | 610 | 1.85% |
| product_name_lenght | float64 | 610 | 1.85% |
| product_description_lenght | float64 | 610 | 1.85% |
| product_photos_qty | float64 | 610 | 1.85% |
| product_weight_g | float64 | 2 | 0.01% |
| product_length_cm | float64 | 2 | 0.01% |
| product_height_cm | float64 | 2 | 0.01% |
| product_width_cm | float64 | 2 | 0.01% |

### Potential primary keys

- `product_id`

## olist_sellers_dataset.csv

- Total rows: 3,095
- Total columns: 4
- Duplicate records: 0

### Columns, data types, and missing values

| Column | Data type | Missing values | Missing % |
| --- | --- | --- | --- |
| seller_id | str | 0 | 0.00% |
| seller_zip_code_prefix | int64 | 0 | 0.00% |
| seller_city | str | 0 | 0.00% |
| seller_state | str | 0 | 0.00% |

### Potential primary keys

- `seller_id`

## product_category_name_translation.csv

- Total rows: 71
- Total columns: 2
- Duplicate records: 0

### Columns, data types, and missing values

| Column | Data type | Missing values | Missing % |
| --- | --- | --- | --- |
| product_category_name | str | 0 | 0.00% |
| product_category_name_english | str | 0 | 0.00% |

### Potential primary keys

- `product_category_name`
- `product_category_name_english`

## Potential foreign keys

Potential relationships are inferred when every non-null distinct source value occurs in an Olist entity's conventional singular `*_id` key. They should be validated before modeling.

| Source file | Source column | Referenced file | Referenced column | Distinct source values | Matched values |
| --- | --- | --- | --- | --- | --- |
| olist_order_items_dataset.csv | order_id | olist_orders_dataset.csv | order_id | 98666 | 98666 |
| olist_order_items_dataset.csv | product_id | olist_products_dataset.csv | product_id | 32951 | 32951 |
| olist_order_items_dataset.csv | seller_id | olist_sellers_dataset.csv | seller_id | 3095 | 3095 |
| olist_order_payments_dataset.csv | order_id | olist_orders_dataset.csv | order_id | 99440 | 99440 |
| olist_order_reviews_dataset.csv | order_id | olist_orders_dataset.csv | order_id | 98673 | 98673 |
| olist_orders_dataset.csv | customer_id | olist_customers_dataset.csv | customer_id | 99441 | 99441 |
