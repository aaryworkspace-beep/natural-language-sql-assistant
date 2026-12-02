# Database schema

```mermaid
erDiagram
    customers ||--o{ orders : places
    orders ||--o{ order_items : contains
    products ||--o{ order_items : includes
    sellers ||--o{ order_items : sells
    orders ||--o{ order_payments : paid_by
    orders ||--o{ order_reviews : has
    product_category_translation |o..o{ products : translates
    geolocation {
        bigint geolocation_id PK
        char geolocation_zip_code_prefix
    }
```

The dotted translation relationship is descriptive, not a foreign key: two categories in the source lack translations. Geolocation is an independent collection of observations; postal prefixes are not unique.

## customers

| Column | Type | Nullable | Key | Meaning |
| --- | --- | --- | --- | --- |
| customer_id | char(32) | NO | PRI | Order-specific customer identifier |
| customer_unique_id | char(32) | NO | MUL | Identifier for a person across orders |
| customer_zip_code_prefix | char(5) | NO | MUL | Five-digit Brazilian postal prefix |
| customer_city | varchar(100) | NO | — | Customer city |
| customer_state | char(2) | NO | — | Brazilian state abbreviation |

## sellers

| Column | Type | Nullable | Key | Meaning |
| --- | --- | --- | --- | --- |
| seller_id | char(32) | NO | PRI | Seller identifier |
| seller_zip_code_prefix | char(5) | NO | MUL | Five-digit Brazilian postal prefix |
| seller_city | varchar(100) | NO | — | Seller city |
| seller_state | char(2) | NO | — | Brazilian state abbreviation |

## product_category_translation

| Column | Type | Nullable | Key | Meaning |
| --- | --- | --- | --- | --- |
| product_category_name | varchar(100) | NO | PRI | Original Portuguese category |
| product_category_name_english | varchar(100) | NO | — | English translation |

## products

| Column | Type | Nullable | Key | Meaning |
| --- | --- | --- | --- | --- |
| product_id | char(32) | NO | PRI | Product identifier |
| product_category_name | varchar(100) | YES | MUL | Portuguese category with optional translation |
| product_name_lenght | int | YES | — | Product name length as provided |
| product_description_lenght | int | YES | — | Description length as provided |
| product_photos_qty | int | YES | — | Number of product photos |
| product_weight_g | int | YES | — | Weight in grams |
| product_length_cm | int | YES | — | Length in centimeters |
| product_height_cm | int | YES | — | Height in centimeters |
| product_width_cm | int | YES | — | Width in centimeters |

## orders

| Column | Type | Nullable | Key | Meaning |
| --- | --- | --- | --- | --- |
| order_id | char(32) | NO | PRI | Order identifier |
| customer_id | char(32) | NO | MUL | Order customer |
| order_status | varchar(30) | NO | MUL | Current order status |
| order_purchase_timestamp | datetime | NO | MUL | Purchase timestamp |
| order_approved_at | datetime | YES | — | Approval timestamp |
| order_delivered_carrier_date | datetime | YES | — | Carrier handoff timestamp |
| order_delivered_customer_date | datetime | YES | — | Customer delivery timestamp |
| order_estimated_delivery_date | datetime | NO | — | Estimated delivery timestamp |

## order_items

| Column | Type | Nullable | Key | Meaning |
| --- | --- | --- | --- | --- |
| order_id | char(32) | NO | PRI | Parent order |
| order_item_id | int | NO | PRI | Item sequence within order |
| product_id | char(32) | NO | MUL | Purchased product |
| seller_id | char(32) | NO | MUL | Seller |
| shipping_limit_date | datetime | NO | — | Shipping deadline |
| price | decimal(12,2) | NO | — | Item price in BRL |
| freight_value | decimal(12,2) | NO | — | Freight charge in BRL |

## order_payments

| Column | Type | Nullable | Key | Meaning |
| --- | --- | --- | --- | --- |
| order_id | char(32) | NO | PRI | Parent order |
| payment_sequential | int | NO | PRI | Payment sequence within order |
| payment_type | varchar(30) | NO | — | Payment method |
| payment_installments | int | NO | — | Installment count |
| payment_value | decimal(12,2) | NO | — | Payment value in BRL |

## order_reviews

| Column | Type | Nullable | Key | Meaning |
| --- | --- | --- | --- | --- |
| review_id | char(32) | NO | PRI | Review identifier, not globally unique |
| order_id | char(32) | NO | PRI | Reviewed order |
| review_score | int | NO | — | Customer rating |
| review_comment_title | text | YES | — | Optional review title |
| review_comment_message | text | YES | — | Optional review message |
| review_creation_date | datetime | NO | — | Review creation timestamp |
| review_answer_timestamp | datetime | NO | — | Review answer timestamp |

## geolocation

| Column | Type | Nullable | Key | Meaning |
| --- | --- | --- | --- | --- |
| geolocation_id | bigint unsigned | NO | PRI | Surrogate identifier for a distinct geographic record |
| geolocation_zip_code_prefix | char(5) | NO | MUL | Five-digit Brazilian postal prefix |
| geolocation_lat | double | NO | — | Latitude |
| geolocation_lng | double | NO | — | Longitude |
| geolocation_city | varchar(150) | NO | — | City as supplied |
| geolocation_state | varchar(10) | NO | — | State as supplied |
