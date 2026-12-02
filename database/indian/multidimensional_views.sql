-- Delivered-only aggregates; each published cell requires >=30 rows and
-- >=30 distinct customers. If any populated cell fails, the entire view
-- returns no rows, preventing direct subtraction of a suppressed child cell.
-- Overlapping aggregates still carry inference and temporal-differencing risk.
CREATE SQL SECURITY DEFINER VIEW analytics_sales_by_state_category AS
SELECT s.State AS state,p.Category AS category,s.Order_Status AS order_status,COUNT(*) AS order_count,SUM(s.Total_Amount) AS total_amount,SUM(s.Quantity) AS units
FROM sales s JOIN products p ON p.Product_ID=s.Product_ID
WHERE s.Order_Status='Delivered' AND NOT EXISTS (SELECT 1 FROM sales x JOIN products y ON y.Product_ID=x.Product_ID WHERE x.Order_Status='Delivered' GROUP BY x.State,y.Category HAVING COUNT(*)<30 OR COUNT(DISTINCT x.Customer_ID)<30)
GROUP BY s.State,p.Category,s.Order_Status HAVING COUNT(*)>=30 AND COUNT(DISTINCT s.Customer_ID)>=30;

CREATE SQL SECURITY DEFINER VIEW analytics_sales_by_city_category AS
SELECT s.State AS state,s.City AS city,p.Category AS category,s.Order_Status AS order_status,COUNT(*) AS order_count,SUM(s.Total_Amount) AS total_amount,SUM(s.Quantity) AS units
FROM sales s JOIN products p ON p.Product_ID=s.Product_ID
WHERE s.Order_Status='Delivered' AND NOT EXISTS (SELECT 1 FROM sales x JOIN products y ON y.Product_ID=x.Product_ID WHERE x.Order_Status='Delivered' GROUP BY x.State,x.City,y.Category HAVING COUNT(*)<30 OR COUNT(DISTINCT x.Customer_ID)<30)
GROUP BY s.State,s.City,p.Category,s.Order_Status HAVING COUNT(*)>=30 AND COUNT(DISTINCT s.Customer_ID)>=30;

CREATE SQL SECURITY DEFINER VIEW analytics_sales_by_state_month AS
SELECT s.State AS state,DATE_FORMAT(s.Order_Date,'%Y-%m') AS order_month,s.Order_Status AS order_status,COUNT(*) AS order_count,SUM(s.Total_Amount) AS total_amount,SUM(s.Quantity) AS units
FROM sales s WHERE s.Order_Status='Delivered' AND NOT EXISTS (SELECT 1 FROM sales x WHERE x.Order_Status='Delivered' GROUP BY x.State,DATE_FORMAT(x.Order_Date,'%Y-%m') HAVING COUNT(*)<30 OR COUNT(DISTINCT x.Customer_ID)<30)
GROUP BY s.State,DATE_FORMAT(s.Order_Date,'%Y-%m'),s.Order_Status HAVING COUNT(*)>=30 AND COUNT(DISTINCT s.Customer_ID)>=30;

CREATE SQL SECURITY DEFINER VIEW analytics_sales_by_category_month AS
SELECT p.Category AS category,DATE_FORMAT(s.Order_Date,'%Y-%m') AS order_month,s.Order_Status AS order_status,COUNT(*) AS order_count,SUM(s.Total_Amount) AS total_amount,SUM(s.Quantity) AS units
FROM sales s JOIN products p ON p.Product_ID=s.Product_ID
WHERE s.Order_Status='Delivered' AND NOT EXISTS (SELECT 1 FROM sales x JOIN products y ON y.Product_ID=x.Product_ID WHERE x.Order_Status='Delivered' GROUP BY y.Category,DATE_FORMAT(x.Order_Date,'%Y-%m') HAVING COUNT(*)<30 OR COUNT(DISTINCT x.Customer_ID)<30)
GROUP BY p.Category,DATE_FORMAT(s.Order_Date,'%Y-%m'),s.Order_Status HAVING COUNT(*)>=30 AND COUNT(DISTINCT s.Customer_ID)>=30;

CREATE SQL SECURITY DEFINER VIEW analytics_sales_by_state_payment AS
SELECT s.State AS state,s.Payment_Mode AS payment_mode,s.Order_Status AS order_status,COUNT(*) AS order_count,SUM(s.Total_Amount) AS total_amount,SUM(s.Quantity) AS units
FROM sales s WHERE s.Order_Status='Delivered' AND NOT EXISTS (SELECT 1 FROM sales x WHERE x.Order_Status='Delivered' GROUP BY x.State,x.Payment_Mode HAVING COUNT(*)<30 OR COUNT(DISTINCT x.Customer_ID)<30)
GROUP BY s.State,s.Payment_Mode,s.Order_Status HAVING COUNT(*)>=30 AND COUNT(DISTINCT s.Customer_ID)>=30;

CREATE SQL SECURITY DEFINER VIEW analytics_sales_by_category_payment AS
SELECT p.Category AS category,s.Payment_Mode AS payment_mode,s.Order_Status AS order_status,COUNT(*) AS order_count,SUM(s.Total_Amount) AS total_amount,SUM(s.Quantity) AS units
FROM sales s JOIN products p ON p.Product_ID=s.Product_ID
WHERE s.Order_Status='Delivered' AND NOT EXISTS (SELECT 1 FROM sales x JOIN products y ON y.Product_ID=x.Product_ID WHERE x.Order_Status='Delivered' GROUP BY y.Category,x.Payment_Mode HAVING COUNT(*)<30 OR COUNT(DISTINCT x.Customer_ID)<30)
GROUP BY p.Category,s.Payment_Mode,s.Order_Status HAVING COUNT(*)>=30 AND COUNT(DISTINCT s.Customer_ID)>=30;

CREATE SQL SECURITY DEFINER VIEW analytics_sales_by_product AS
SELECT p.Product_Name AS product_name,p.Category AS category,s.Order_Status AS order_status,COUNT(*) AS order_count,SUM(s.Total_Amount) AS total_amount,SUM(s.Quantity) AS units
FROM sales s JOIN products p ON p.Product_ID=s.Product_ID
WHERE s.Order_Status='Delivered' AND NOT EXISTS (SELECT 1 FROM sales x JOIN products y ON y.Product_ID=x.Product_ID WHERE x.Order_Status='Delivered' GROUP BY y.Product_Name,y.Category HAVING COUNT(*)<30 OR COUNT(DISTINCT x.Customer_ID)<30)
GROUP BY p.Product_Name,p.Category,s.Order_Status HAVING COUNT(*)>=30 AND COUNT(DISTINCT s.Customer_ID)>=30;

CREATE SQL SECURITY DEFINER VIEW analytics_sales_by_brand AS
SELECT p.Brand AS brand,s.Order_Status AS order_status,COUNT(*) AS order_count,SUM(s.Total_Amount) AS total_amount,SUM(s.Quantity) AS units
FROM sales s JOIN products p ON p.Product_ID=s.Product_ID
WHERE s.Order_Status='Delivered' AND NOT EXISTS (SELECT 1 FROM sales x JOIN products y ON y.Product_ID=x.Product_ID WHERE x.Order_Status='Delivered' GROUP BY y.Brand HAVING COUNT(*)<30 OR COUNT(DISTINCT x.Customer_ID)<30)
GROUP BY p.Brand,s.Order_Status HAVING COUNT(*)>=30 AND COUNT(DISTINCT s.Customer_ID)>=30;
