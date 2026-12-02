-- Fixed aggregate views for the external analytics account. No customer, order,
-- product identifier, direct contact information, or review text is exposed.
-- Groups smaller than 30 rows are suppressed. This is not formal anonymization.
CREATE SQL SECURITY DEFINER VIEW analytics_sales_monthly AS
SELECT DATE_FORMAT(Order_Date, '%Y-%m') AS order_month, Order_Status AS order_status,
       COUNT(*) AS order_count, SUM(Quantity) AS units,
       SUM(Order_Value) AS gross_order_value, SUM(Total_Amount) AS total_amount,
       SUM(Coupon_Discount) AS coupon_discount
FROM sales GROUP BY DATE_FORMAT(Order_Date, '%Y-%m'), Order_Status HAVING COUNT(*) >= 30;

CREATE SQL SECURITY DEFINER VIEW analytics_sales_by_state AS
SELECT State AS state, Order_Status AS order_status, COUNT(*) AS order_count,
       SUM(Quantity) AS units, SUM(Order_Value) AS gross_order_value, SUM(Total_Amount) AS total_amount
FROM sales GROUP BY State, Order_Status HAVING COUNT(*) >= 30;

CREATE SQL SECURITY DEFINER VIEW analytics_sales_by_category AS
SELECT p.Category AS category, s.Order_Status AS order_status, COUNT(*) AS order_count,
       SUM(s.Quantity) AS units, SUM(s.Order_Value) AS gross_order_value, SUM(s.Total_Amount) AS total_amount
FROM sales s JOIN products p ON p.Product_ID=s.Product_ID GROUP BY p.Category, s.Order_Status HAVING COUNT(*) >= 30;

CREATE SQL SECURITY DEFINER VIEW analytics_sales_by_payment AS
SELECT Payment_Mode AS payment_mode, Order_Status AS order_status, COUNT(*) AS order_count,
       SUM(Order_Value) AS gross_order_value, SUM(Total_Amount) AS total_amount
FROM sales GROUP BY Payment_Mode, Order_Status HAVING COUNT(*) >= 30;

CREATE SQL SECURITY DEFINER VIEW analytics_sales_by_coupon AS
SELECT CASE WHEN Coupon_Code IS NULL THEN 'no_coupon' ELSE 'coupon_used' END AS coupon_usage,
       Order_Status AS order_status, COUNT(*) AS order_count, SUM(Coupon_Discount) AS coupon_discount,
       SUM(Total_Amount) AS total_amount
FROM sales GROUP BY CASE WHEN Coupon_Code IS NULL THEN 'no_coupon' ELSE 'coupon_used' END, Order_Status HAVING COUNT(*) >= 30;

CREATE SQL SECURITY DEFINER VIEW analytics_sales_by_rating AS
SELECT Rating AS rating, Order_Status AS order_status, COUNT(*) AS order_count
FROM sales GROUP BY Rating, Order_Status HAVING COUNT(*) >= 30;

CREATE SQL SECURITY DEFINER VIEW analytics_customer_tiers AS
SELECT Customer_Tier AS customer_tier, COUNT(*) AS customer_count,
       SUM(Total_Orders) AS source_total_orders, SUM(Total_Spent) AS source_total_spent
FROM customers GROUP BY Customer_Tier HAVING COUNT(*) >= 30;

CREATE SQL SECURITY DEFINER VIEW analytics_inventory AS
SELECT Category AS category, COUNT(*) AS product_count, SUM(Stock_Quantity) AS stock_quantity,
       AVG(Selling_Price) AS average_selling_price
FROM products GROUP BY Category HAVING COUNT(*) >= 30;
