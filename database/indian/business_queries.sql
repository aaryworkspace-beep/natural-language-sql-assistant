-- Q01 | Easy | How many orders are recorded and what is their total order value?
SELECT COUNT(*) AS order_count, SUM(Order_Value) AS gross_order_value FROM sales;

-- Q02 | Easy | How many delivered orders and how much delivered net sales are recorded?
SELECT COUNT(*) AS delivered_orders, SUM(Total_Amount) AS delivered_net_sales FROM sales WHERE Order_Status = 'Delivered';

-- Q03 | Easy | How many orders are in each recorded status?
SELECT Order_Status, COUNT(*) AS order_count FROM sales GROUP BY Order_Status ORDER BY order_count DESC, Order_Status;

-- Q04 | Easy | What is the delivered average order value?
SELECT ROUND(AVG(Total_Amount), 2) AS delivered_average_order_value FROM sales WHERE Order_Status = 'Delivered';

-- Q05 | Easy | How many customers and products are in the catalog?
SELECT (SELECT COUNT(*) FROM customers) AS customers, (SELECT COUNT(*) FROM products) AS products;

-- Q06 | Easy | How are customers distributed by tier?
SELECT Customer_Tier, COUNT(*) AS customer_count FROM customers GROUP BY Customer_Tier ORDER BY customer_count DESC, Customer_Tier;

-- Q07 | Easy | How many sales used each payment mode?
SELECT Payment_Mode, COUNT(*) AS order_count FROM sales GROUP BY Payment_Mode ORDER BY order_count DESC, Payment_Mode;

-- Q08 | Easy | How many sales have a rating and how many do not?
SELECT COUNT(Rating) AS rated_orders, COUNT(*) - COUNT(Rating) AS unrated_orders, ROUND(AVG(Rating), 2) AS average_rating FROM sales;

-- Q09 | Easy | How many orders have a coupon code?
SELECT COUNT(Coupon_Code) AS coupon_orders, COUNT(*) - COUNT(Coupon_Code) AS no_coupon_orders FROM sales;

-- Q10 | Easy | How many products are in each category?
SELECT Category, COUNT(*) AS product_count FROM products GROUP BY Category ORDER BY product_count DESC, Category;

-- Q11 | Easy | How many delivered sales have written reviews?
SELECT COUNT(*) AS delivered_orders, COUNT(Review_Text) AS reviewed_orders FROM sales WHERE Order_Status = 'Delivered';

-- Q12 | Medium | What are the yearly delivered order counts and net sales?
SELECT YEAR(Order_Date) AS order_year, COUNT(*) AS delivered_orders, SUM(Total_Amount) AS delivered_net_sales FROM sales WHERE Order_Status = 'Delivered' GROUP BY YEAR(Order_Date) ORDER BY order_year;

-- Q13 | Medium | What are the monthly delivered order counts and net sales?
SELECT DATE_FORMAT(Order_Date, '%Y-%m') AS order_month, COUNT(*) AS delivered_orders, SUM(Total_Amount) AS delivered_net_sales FROM sales WHERE Order_Status = 'Delivered' GROUP BY DATE_FORMAT(Order_Date, '%Y-%m') ORDER BY order_month;

-- Q14 | Medium | Which ten products have the highest delivered net sales?
SELECT p.Product_ID, p.Product_Name, SUM(s.Total_Amount) AS delivered_net_sales FROM sales s JOIN products p ON p.Product_ID = s.Product_ID WHERE s.Order_Status = 'Delivered' GROUP BY p.Product_ID, p.Product_Name ORDER BY delivered_net_sales DESC, p.Product_ID LIMIT 10;

-- Q15 | Medium | Which categories produce the most delivered net sales?
SELECT p.Category, COUNT(*) AS delivered_orders, SUM(s.Total_Amount) AS delivered_net_sales FROM sales s JOIN products p ON p.Product_ID = s.Product_ID WHERE s.Order_Status = 'Delivered' GROUP BY p.Category ORDER BY delivered_net_sales DESC, p.Category;

-- Q16 | Medium | How do delivered sales vary by sales state?
SELECT State, COUNT(*) AS delivered_orders, SUM(Total_Amount) AS delivered_net_sales FROM sales WHERE Order_Status = 'Delivered' GROUP BY State ORDER BY delivered_net_sales DESC, State;

-- Q17 | Medium | Which ten state and city combinations have the highest delivered sales?
SELECT State, City, COUNT(*) AS delivered_orders, SUM(Total_Amount) AS delivered_net_sales FROM sales WHERE Order_Status = 'Delivered' GROUP BY State, City ORDER BY delivered_net_sales DESC, State, City LIMIT 10;

-- Q18 | Medium | How do delivered customers and sales vary by customer tier?
SELECT c.Customer_Tier, COUNT(DISTINCT c.Customer_ID) AS purchasing_customers, COUNT(*) AS delivered_orders, SUM(s.Total_Amount) AS delivered_net_sales FROM customers c JOIN sales s ON s.Customer_ID = c.Customer_ID WHERE s.Order_Status = 'Delivered' GROUP BY c.Customer_Tier ORDER BY delivered_net_sales DESC, c.Customer_Tier;

-- Q19 | Medium | Which ten customers have the highest delivered purchase amounts?
SELECT Customer_ID, COUNT(*) AS delivered_orders, SUM(Total_Amount) AS delivered_net_sales FROM sales WHERE Order_Status = 'Delivered' GROUP BY Customer_ID ORDER BY delivered_net_sales DESC, Customer_ID LIMIT 10;

-- Q20 | Medium | How many customers have one versus multiple delivered orders?
SELECT CASE WHEN delivered_orders = 1 THEN 'one' ELSE 'multiple' END AS purchase_frequency, COUNT(*) AS customers FROM (SELECT Customer_ID, COUNT(*) AS delivered_orders FROM sales WHERE Order_Status = 'Delivered' GROUP BY Customer_ID) d GROUP BY purchase_frequency ORDER BY purchase_frequency;

-- Q21 | Medium | How do delivered net sales compare across payment methods?
SELECT Payment_Mode, COUNT(*) AS delivered_orders, SUM(Total_Amount) AS delivered_net_sales FROM sales WHERE Order_Status = 'Delivered' GROUP BY Payment_Mode ORDER BY delivered_net_sales DESC, Payment_Mode;

-- Q22 | Medium | What coupon discounts are recorded for each non-null coupon code?
SELECT Coupon_Code, COUNT(*) AS order_count, SUM(Coupon_Discount) AS coupon_discount FROM sales WHERE Coupon_Code IS NOT NULL GROUP BY Coupon_Code ORDER BY coupon_discount DESC, Coupon_Code;

-- Q23 | Medium | How are ratings distributed among rated orders?
SELECT Rating, COUNT(*) AS rated_orders FROM sales WHERE Rating IS NOT NULL GROUP BY Rating ORDER BY Rating;

-- Q24 | Medium | How long from order to recorded delivery for delivered orders by state?
SELECT State, COUNT(*) AS delivered_orders, ROUND(AVG(DATEDIFF(Delivery_Date, Order_Date)), 2) AS average_delivery_days FROM sales WHERE Order_Status = 'Delivered' GROUP BY State ORDER BY average_delivery_days DESC, State;

-- Q25 | Medium | Which ten products have the lowest recorded stock?
SELECT Product_ID, Product_Name, Category, Stock_Quantity FROM products ORDER BY Stock_Quantity, Product_ID LIMIT 10;

-- Q26 | Medium | How many orders and how much order value are cancelled or returned?
SELECT Order_Status, COUNT(*) AS order_count, SUM(Order_Value) AS gross_order_value FROM sales WHERE Order_Status IN ('Cancelled', 'Returned') GROUP BY Order_Status ORDER BY Order_Status;

-- Q27 | Medium | How do delivered net sales and customer counts vary by age group recorded on sales?
SELECT Customer_Age_Group, COUNT(DISTINCT Customer_ID) AS customers, COUNT(*) AS delivered_orders, SUM(Total_Amount) AS delivered_net_sales FROM sales WHERE Order_Status = 'Delivered' GROUP BY Customer_Age_Group ORDER BY delivered_net_sales DESC, Customer_Age_Group;

-- Q28 | Advanced | What is the month-over-month change in delivered net sales?
WITH monthly AS (SELECT DATE_FORMAT(Order_Date, '%Y-%m') AS order_month, SUM(Total_Amount) AS net_sales FROM sales WHERE Order_Status = 'Delivered' GROUP BY DATE_FORMAT(Order_Date, '%Y-%m')) SELECT order_month, net_sales, LAG(net_sales) OVER (ORDER BY order_month) AS previous_month_sales, net_sales - LAG(net_sales) OVER (ORDER BY order_month) AS sales_change FROM monthly ORDER BY order_month;

-- Q29 | Advanced | Which top three products by delivered sales belong to each category?
WITH totals AS (SELECT p.Category, p.Product_ID, p.Product_Name, SUM(s.Total_Amount) AS net_sales FROM products p JOIN sales s ON s.Product_ID = p.Product_ID WHERE s.Order_Status = 'Delivered' GROUP BY p.Category, p.Product_ID, p.Product_Name), ranked AS (SELECT totals.*, ROW_NUMBER() OVER (PARTITION BY Category ORDER BY net_sales DESC, Product_ID) AS product_rank FROM totals) SELECT Category, Product_ID, Product_Name, net_sales, product_rank FROM ranked WHERE product_rank <= 3 ORDER BY Category, product_rank;

-- Q30 | Advanced | Which five states have the highest percentage of cancelled orders?
SELECT State, COUNT(*) AS total_orders, SUM(Order_Status = 'Cancelled') AS cancelled_orders, ROUND(100.0 * SUM(Order_Status = 'Cancelled') / COUNT(*), 2) AS cancelled_pct FROM sales GROUP BY State ORDER BY cancelled_pct DESC, State LIMIT 5;

-- Q31 | Advanced | What are the top five customers by delivered sales within each tier?
WITH totals AS (SELECT c.Customer_Tier, c.Customer_ID, SUM(s.Total_Amount) AS net_sales FROM customers c JOIN sales s ON s.Customer_ID = c.Customer_ID WHERE s.Order_Status = 'Delivered' GROUP BY c.Customer_Tier, c.Customer_ID), ranked AS (SELECT totals.*, ROW_NUMBER() OVER (PARTITION BY Customer_Tier ORDER BY net_sales DESC, Customer_ID) AS customer_rank FROM totals) SELECT Customer_Tier, Customer_ID, net_sales, customer_rank FROM ranked WHERE customer_rank <= 5 ORDER BY Customer_Tier, customer_rank;

-- Q32 | Advanced | How many customers have no delivered orders?
SELECT COUNT(*) AS customers_without_delivered_orders FROM customers c WHERE NOT EXISTS (SELECT 1 FROM sales s WHERE s.Customer_ID = c.Customer_ID AND s.Order_Status = 'Delivered');

-- Q33 | Advanced | Which categories have an average delivered order rating above the overall delivered average?
SELECT p.Category, COUNT(s.Rating) AS rated_orders, ROUND(AVG(s.Rating), 3) AS average_rating FROM products p JOIN sales s ON s.Product_ID = p.Product_ID WHERE s.Order_Status = 'Delivered' AND s.Rating IS NOT NULL GROUP BY p.Category HAVING AVG(s.Rating) > (SELECT AVG(Rating) FROM sales WHERE Order_Status = 'Delivered' AND Rating IS NOT NULL) ORDER BY average_rating DESC, p.Category;

-- Q34 | Advanced | What are the average days between consecutive delivered orders for repeat customers?
WITH ordered AS (SELECT Customer_ID, Order_ID, Order_Date, LAG(Order_Date) OVER (PARTITION BY Customer_ID ORDER BY Order_Date, Order_Time, Order_ID) AS previous_date FROM sales WHERE Order_Status = 'Delivered') SELECT COUNT(*) AS repeat_order_intervals, ROUND(AVG(DATEDIFF(Order_Date, previous_date)), 2) AS average_days_between_orders FROM ordered WHERE previous_date IS NOT NULL;

-- Q35 | Advanced | Which five categories have the highest returned share of all recorded orders?
SELECT p.Category, COUNT(*) AS orders, SUM(s.Order_Status = 'Returned') AS returned_orders, ROUND(100.0 * SUM(s.Order_Status = 'Returned') / COUNT(*), 2) AS returned_pct FROM products p JOIN sales s ON s.Product_ID = p.Product_ID GROUP BY p.Category ORDER BY returned_pct DESC, p.Category LIMIT 5;

-- Q36 | Advanced | Which records have negative order totals and how are they calculated?
SELECT Order_ID, Order_Status, Order_Value, Shipping_Cost, Coupon_Code, Coupon_Discount, Total_Amount, Order_Value + Shipping_Cost - Coupon_Discount AS calculated_total FROM sales WHERE Total_Amount < 0 ORDER BY Order_ID;

-- Q37 | Advanced | Which categories have the most delivered units and what is their recorded inventory?
WITH delivered AS (SELECT Product_ID, SUM(Quantity) AS units FROM sales WHERE Order_Status = 'Delivered' GROUP BY Product_ID) SELECT p.Category, SUM(COALESCE(d.units, 0)) AS delivered_units, SUM(p.Stock_Quantity) AS catalog_stock FROM products p LEFT JOIN delivered d ON d.Product_ID = p.Product_ID GROUP BY p.Category ORDER BY delivered_units DESC, p.Category;
