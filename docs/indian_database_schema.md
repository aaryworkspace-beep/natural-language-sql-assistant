# Indian e-commerce database schema

```mermaid
erDiagram
    customers ||--o{ sales : places
    products ||--o{ sales : includes
    customers {
        varchar Customer_ID PK
    }
    products {
        varchar Product_ID PK
    }
    sales {
        varchar Order_ID PK
        varchar Customer_ID FK
        varchar Product_ID FK
    }
```

The sales table preserves source customer geography and age as recorded on each sale. Monetary currency is unspecified.

## customers

| Column | Type | Nullable | Key | Meaning |
| --- | --- | --- | --- | --- |
| Customer_ID | varchar(32) | NO | PRI | Original customer identifier |
| Customer_Name | varchar(150) | NO | — | Customer name from source |
| Gender | varchar(30) | NO | — | Gender as recorded |
| Age | smallint unsigned | NO | — | Age as recorded |
| Age_Group | varchar(20) | NO | — | Age group as recorded |
| Date_of_Birth | date | NO | — | Date of birth |
| Email | varchar(254) | NO | — | Customer email |
| Phone | varchar(32) | NO | — | Customer phone including country prefix |
| City | varchar(100) | NO | MUL | Customer city |
| State | varchar(100) | NO | MUL | Customer state |
| Pincode | varchar(10) | NO | MUL | Postal code as text |
| Registration_Date | date | NO | MUL | Registration date |
| Customer_Tier | varchar(32) | NO | MUL | Customer tier |
| Total_Orders | int unsigned | NO | — | Source customer order count |
| Total_Spent | decimal(15,2) | NO | — | Source spending total, currency unspecified |

## products

| Column | Type | Nullable | Key | Meaning |
| --- | --- | --- | --- | --- |
| Product_ID | varchar(32) | NO | PRI | Original product identifier |
| Product_Name | varchar(200) | NO | — | Product name |
| Category | varchar(100) | NO | MUL | Product category |
| Brand | varchar(100) | NO | MUL | Product brand |
| Original_Price | decimal(15,2) | NO | — | Original price, currency unspecified |
| Discount_Percent | decimal(5,2) | NO | — | Discount percentage |
| Discount_Amount | decimal(15,2) | NO | — | Discount amount, currency unspecified |
| Selling_Price | decimal(15,2) | NO | MUL | Selling price, currency unspecified |
| Stock_Quantity | int unsigned | NO | — | Stock quantity |
| Weight_kg | decimal(10,3) | NO | — | Product weight in kilograms |
| Avg_Rating | decimal(4,2) | NO | — | Source average rating |
| Total_Reviews | int unsigned | NO | — | Source review count |

## sales

| Column | Type | Nullable | Key | Meaning |
| --- | --- | --- | --- | --- |
| Order_ID | varchar(32) | NO | PRI | Original order identifier |
| Customer_ID | varchar(32) | NO | MUL | Purchasing customer |
| Product_ID | varchar(32) | NO | MUL | Purchased product |
| Order_Date | date | NO | MUL | Order date |
| Order_Time | time | NO | — | Order time |
| Delivery_Date | date | NO | MUL | Delivery date as provided |
| Quantity | int unsigned | NO | — | Quantity sold |
| Unit_Price | decimal(15,2) | NO | — | Unit price, currency unspecified |
| Order_Value | decimal(15,2) | NO | — | Order value, currency unspecified |
| Shipping_Cost | decimal(15,2) | NO | — | Shipping cost, currency unspecified |
| Coupon_Code | varchar(64) | YES | — | Optional coupon code |
| Coupon_Discount | decimal(15,2) | NO | — | Coupon discount, currency unspecified |
| Total_Amount | decimal(15,2) | NO | MUL | Source total, including any negative values, currency unspecified |
| Payment_Mode | varchar(40) | NO | MUL | Payment method |
| Order_Status | varchar(40) | NO | MUL | Order status as recorded |
| Rating | decimal(3,1) | YES | — | Optional customer rating |
| Review_Text | text | YES | — | Optional review |
| City | varchar(100) | NO | MUL | Sales city as recorded |
| State | varchar(100) | NO | MUL | Sales state as recorded |
| Customer_Age | smallint unsigned | NO | — | Customer age recorded on sale |
| Customer_Age_Group | varchar(20) | NO | — | Customer age group recorded on sale |

## Delivered-order analytics views

Each view below uses the prefix `analytics_sales_by_`. Its grain is one row per displayed dimension combination for delivered orders. Each exposes `order_status`, `order_count`, `total_amount` (delivered net sales in unspecified currency), and `units` (sum of source quantities).

| View suffix | Dimensions | Published groups |
| --- | --- | ---: |
| state_category | Sale state and product category | 70 |
| city_category | Sale city and product category | 273 |
| state_month | Sale state and order month | 250 |
| category_month | Product category and order month | 175 |
| state_payment | Sale state and payment method | 40 |
| category_payment | Product category and payment method | 24 |
| product | Product name and category, across all product IDs sharing that pair | 350 |
| brand | Product brand nationally | 33 |

Each view independently covers the same 200,139 delivered orders. Adding totals across views counts orders repeatedly. See the [view SQL](../database/indian/multidimensional_views.sql) and [suppression rules](multidimensional_privacy_review.md).
