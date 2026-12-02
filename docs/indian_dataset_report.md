# Indian E-Commerce Dataset Inspection Report

Generated: 2026-12-01 10:25:40 UTC

Source: [Kaggle dataset](https://www.kaggle.com/datasets/jatinkhandelwal112/indian-e-commerce-sales-analytics-dataset); KaggleHub handle `jatinkhandelwal112/indian-e-commerce-sales-analytics-dataset`.

Pandas inferred types are reported as read; date and time strings were not parsed. Default Pandas missing-value detection applies. Candidate keys and relationships are observations, not declared constraints.

## Files

| File | Size (bytes) | Rows | Columns | Duplicate rows |
| --- | --- | --- | --- | --- |
| customers.csv | 5810811 | 40000 | 15 | 0 |
| products.csv | 172351 | 2000 | 12 | 0 |
| sales.csv | 39659087 | 250000 | 21 | 0 |

## customers.csv

| Column | Pandas dtype | Missing | Missing % | Distinct non-null |
| --- | --- | ---: | ---: | ---: |
| Customer_ID | str | 0 | 0.00% | 40,000 |
| Customer_Name | str | 0 | 0.00% | 927 |
| Gender | str | 0 | 0.00% | 2 |
| Age | int64 | 0 | 0.00% | 58 |
| Age_Group | str | 0 | 0.00% | 6 |
| Date_of_Birth | str | 0 | 0.00% | 58 |
| Email | str | 0 | 0.00% | 26,567 |
| Phone | str | 0 | 0.00% | 40,000 |
| City | str | 0 | 0.00% | 39 |
| State | str | 0 | 0.00% | 10 |
| Pincode | int64 | 0 | 0.00% | 39,077 |
| Registration_Date | str | 0 | 0.00% | 366 |
| Customer_Tier | str | 0 | 0.00% | 3 |
| Total_Orders | int64 | 0 | 0.00% | 18 |
| Total_Spent | float64 | 0 | 0.00% | 39,522 |

Single-column uniqueness candidates: `Customer_ID`, `Phone`. Uniqueness alone does not establish a primary key.

## products.csv

| Column | Pandas dtype | Missing | Missing % | Distinct non-null |
| --- | --- | ---: | ---: | ---: |
| Product_ID | str | 0 | 0.00% | 2,000 |
| Product_Name | str | 0 | 0.00% | 350 |
| Category | str | 0 | 0.00% | 7 |
| Brand | str | 0 | 0.00% | 33 |
| Original_Price | float64 | 0 | 0.00% | 2,000 |
| Discount_Percent | int64 | 0 | 0.00% | 46 |
| Discount_Amount | float64 | 0 | 0.00% | 1,997 |
| Selling_Price | float64 | 0 | 0.00% | 2,000 |
| Stock_Quantity | int64 | 0 | 0.00% | 855 |
| Weight_kg | float64 | 0 | 0.00% | 472 |
| Avg_Rating | float64 | 0 | 0.00% | 66 |
| Total_Reviews | int64 | 0 | 0.00% | 122 |

Single-column uniqueness candidates: `Product_ID`, `Original_Price`, `Selling_Price`. Uniqueness alone does not establish a primary key.

## sales.csv

| Column | Pandas dtype | Missing | Missing % | Distinct non-null |
| --- | --- | ---: | ---: | ---: |
| Order_ID | str | 0 | 0.00% | 250,000 |
| Customer_ID | str | 0 | 0.00% | 39,914 |
| Product_ID | str | 0 | 0.00% | 2,000 |
| Order_Date | str | 0 | 0.00% | 760 |
| Order_Time | str | 0 | 0.00% | 1,440 |
| Delivery_Date | str | 0 | 0.00% | 765 |
| Quantity | int64 | 0 | 0.00% | 3 |
| Unit_Price | float64 | 0 | 0.00% | 2,000 |
| Order_Value | float64 | 0 | 0.00% | 5,968 |
| Shipping_Cost | float64 | 0 | 0.00% | 3,938 |
| Coupon_Code | str | 199,815 | 79.93% | 3 |
| Coupon_Discount | float64 | 0 | 0.00% | 4,407 |
| Total_Amount | float64 | 0 | 0.00% | 31,014 |
| Payment_Mode | str | 0 | 0.00% | 4 |
| Order_Status | str | 0 | 0.00% | 5 |
| Rating | float64 | 129,970 | 51.99% | 3 |
| Review_Text | str | 129,970 | 51.99% | 9 |
| City | str | 0 | 0.00% | 39 |
| State | str | 0 | 0.00% | 10 |
| Customer_Age | int64 | 0 | 0.00% | 58 |
| Customer_Age_Group | str | 0 | 0.00% | 6 |

Single-column uniqueness candidates: `Order_ID`. Uniqueness alone does not establish a primary key.

## Candidate keys and relationships

The following ID fields were checked by name and value. Counts refer to rows, not just distinct IDs. These relationships are inferred and require domain confirmation.

| Source | Candidate parent | Null source rows | Unmatched source rows | Parent unique and non-null |
| --- | --- | --- | --- | --- |
| sales.csv.Customer_ID | customers.csv.Customer_ID | 0 | 0 | yes |
| sales.csv.Product_ID | products.csv.Product_ID | 0 | 0 | yes |

- `customers.csv.Customer_ID`: 0 missing values; 0 duplicate values; a candidate primary key.

- `products.csv.Product_ID`: 0 missing values; 0 duplicate values; a candidate primary key.

- `sales.csv.Order_ID`: 0 missing values; 0 duplicate values; a candidate primary key.

## Cities, states, payment methods and currency

The following counts describe values present in the source, without geographic validation. No separate currency field or currency unit is established by the CSV headers; monetary values alone do not prove a currency.

### customers.csv: City

Distinct non-null values: 39.

| Value | Rows |
| --- | --- |
| New Delhi | 1,105 |
| Madurai | 1,104 |
| Howrah | 1,099 |
| Kanpur | 1,075 |
| Patiala | 1,071 |
| Varanasi | 1,071 |
| Chennai | 1,069 |
| Amritsar | 1,067 |
| Alwar | 1,057 |
| Kolkata | 1,041 |
| Palwal | 1,038 |
| Surat | 1,037 |
| Dwarka | 1,036 |
| Agra | 1,036 |
| Vadodara | 1,033 |
| Sohna | 1,032 |
| Thane | 1,031 |
| Mysore | 1,031 |
| Mangalore | 1,027 |
| Lucknow | 1,026 |
| Panipat | 1,022 |
| Jaipur | 1,022 |
| Mumbai | 1,021 |
| Gurugram | 1,018 |
| Nagpur | 1,016 |
| Faridabad | 1,014 |
| Noida | 1,010 |
| Durgapur | 1,000 |
| Jodhpur | 998 |
| Coimbatore | 997 |
| Ludhiana | 995 |
| Udaipur | 994 |
| Kota | 986 |
| Rajkot | 986 |
| Pune | 982 |
| Delhi NCR | 975 |
| Ahmedabad | 970 |
| Bangalore | 958 |
| Jalandhar | 950 |

### customers.csv: State

Distinct non-null values: 10.

| Value | Rows |
| --- | --- |
| UP | 5,218 |
| Haryana | 5,124 |
| Rajasthan | 5,057 |
| Punjab | 4,083 |
| Maharashtra | 4,050 |
| Gujarat | 4,026 |
| Tamil Nadu | 3,170 |
| West Bengal | 3,140 |
| Delhi | 3,116 |
| Karnataka | 3,016 |

### sales.csv: Payment_Mode

Distinct non-null values: 4.

| Value | Rows |
| --- | --- |
| UPI | 128,474 |
| COD | 82,093 |
| Debit Card | 28,856 |
| Credit Card | 10,577 |

### sales.csv: City

Distinct non-null values: 39.

| Value | Rows |
| --- | --- |
| Madurai | 6,946 |
| Howrah | 6,867 |
| New Delhi | 6,840 |
| Varanasi | 6,762 |
| Chennai | 6,668 |
| Kanpur | 6,644 |
| Patiala | 6,616 |
| Mysore | 6,601 |
| Alwar | 6,587 |
| Vadodara | 6,583 |
| Dwarka | 6,562 |
| Surat | 6,536 |
| Amritsar | 6,526 |
| Thane | 6,522 |
| Palwal | 6,473 |
| Lucknow | 6,443 |
| Gurugram | 6,442 |
| Agra | 6,438 |
| Sohna | 6,430 |
| Kolkata | 6,379 |
| Mumbai | 6,373 |
| Faridabad | 6,371 |
| Mangalore | 6,368 |
| Nagpur | 6,357 |
| Panipat | 6,348 |
| Noida | 6,344 |
| Jaipur | 6,331 |
| Jodhpur | 6,304 |
| Kota | 6,235 |
| Pune | 6,226 |
| Ludhiana | 6,216 |
| Udaipur | 6,209 |
| Durgapur | 6,204 |
| Coimbatore | 6,178 |
| Delhi NCR | 6,122 |
| Rajkot | 6,074 |
| Bangalore | 6,020 |
| Ahmedabad | 5,978 |
| Jalandhar | 5,877 |

### sales.csv: State

Distinct non-null values: 10.

| Value | Rows |
| --- | --- |
| UP | 32,631 |
| Haryana | 32,064 |
| Rajasthan | 31,666 |
| Maharashtra | 25,478 |
| Punjab | 25,235 |
| Gujarat | 25,171 |
| Tamil Nadu | 19,792 |
| Delhi | 19,524 |
| West Bengal | 19,450 |
| Karnataka | 18,989 |
