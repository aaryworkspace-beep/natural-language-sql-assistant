-- P01 | Easy | How many delivered orders are represented by state and category?
SELECT SUM(order_count) AS delivered_orders FROM analytics_sales_by_state_category;
-- P02 | Easy | What is the delivered net sales total by state and category?
SELECT SUM(total_amount) AS delivered_net_sales FROM analytics_sales_by_state_category;
-- P03 | Easy | Which category has the highest delivered net sales in Haryana?
SELECT category,total_amount,order_count FROM analytics_sales_by_state_category WHERE state='Haryana' ORDER BY total_amount DESC,category LIMIT 1;
-- P04 | Easy | Which five categories have the most delivered units in Haryana?
SELECT category,units FROM analytics_sales_by_state_category WHERE state='Haryana' ORDER BY units DESC,category LIMIT 5;
-- P05 | Easy | Which five states have the highest delivered electronics net sales?
SELECT state,total_amount FROM analytics_sales_by_state_category WHERE category='Electronics' ORDER BY total_amount DESC,state LIMIT 5;
-- P06 | Easy | Which city and category combinations have the most delivered orders?
SELECT state,city,category,order_count FROM analytics_sales_by_city_category ORDER BY order_count DESC,state,city,category LIMIT 5;
-- P07 | Easy | What is the delivered net sales by category in Pune?
SELECT category,total_amount FROM analytics_sales_by_city_category WHERE state='Maharashtra' AND city='Pune' ORDER BY total_amount DESC,category;
-- P08 | Easy | Which category had the most delivered orders in Chennai?
SELECT category,order_count FROM analytics_sales_by_city_category WHERE city='Chennai' AND state='Tamil Nadu' ORDER BY order_count DESC,category LIMIT 1;
-- P09 | Easy | Which brand generated the highest delivered net sales?
SELECT brand,total_amount,order_count FROM analytics_sales_by_brand ORDER BY total_amount DESC,brand LIMIT 1;
-- P10 | Easy | Which five brands sold the most delivered units?
SELECT brand,units FROM analytics_sales_by_brand ORDER BY units DESC,brand LIMIT 5;
-- P11 | Easy | Which five product names have the highest delivered sales nationally?
SELECT product_name,category,total_amount FROM analytics_sales_by_product ORDER BY total_amount DESC,product_name,category LIMIT 5;
-- P12 | Easy | Which five product names sold the most delivered units nationally?
SELECT product_name,category,units FROM analytics_sales_by_product ORDER BY units DESC,product_name,category LIMIT 5;
-- P13 | Medium | How many delivered orders and net sales are recorded by state for UPI?
SELECT state,order_count,total_amount FROM analytics_sales_by_state_payment WHERE payment_mode='UPI' ORDER BY order_count DESC,state LIMIT 5;
-- P14 | Medium | What payment methods were used for delivered orders in Maharashtra?
SELECT payment_mode,order_count,total_amount FROM analytics_sales_by_state_payment WHERE state='Maharashtra' ORDER BY order_count DESC,payment_mode;
-- P15 | Medium | Which payment modes are most popular for delivered Electronics orders?
SELECT payment_mode,order_count FROM analytics_sales_by_category_payment WHERE category='Electronics' ORDER BY order_count DESC,payment_mode;
-- P16 | Medium | Which categories have the most delivered debit card orders?
SELECT category,order_count FROM analytics_sales_by_category_payment WHERE payment_mode='Debit Card' ORDER BY order_count DESC,category;
-- P17 | Medium | Which five months had the largest delivered net sales in Haryana?
SELECT order_month,total_amount FROM analytics_sales_by_state_month WHERE state='Haryana' ORDER BY total_amount DESC,order_month LIMIT 5;
-- P18 | Medium | What are Haryana delivered sales by year?
SELECT LEFT(order_month,4) AS order_year,SUM(order_count) AS orders,SUM(total_amount) AS amount FROM analytics_sales_by_state_month WHERE state='Haryana' GROUP BY LEFT(order_month,4) ORDER BY order_year;
-- P19 | Medium | What were the five highest delivered sales months for Electronics?
SELECT order_month,total_amount FROM analytics_sales_by_category_month WHERE category='Electronics' ORDER BY total_amount DESC,order_month LIMIT 5;
-- P20 | Medium | What are annual delivered sales for each category in 2025?
SELECT category,SUM(total_amount) AS amount FROM analytics_sales_by_category_month WHERE order_month LIKE '2025-%' GROUP BY category ORDER BY amount DESC,category;
-- P21 | Medium | Which five state and category combinations have the highest delivered sales?
SELECT state,category,total_amount FROM analytics_sales_by_state_category ORDER BY total_amount DESC,state,category LIMIT 5;
-- P22 | Medium | Which five city and category combinations have the highest delivered sales?
SELECT state,city,category,total_amount FROM analytics_sales_by_city_category ORDER BY total_amount DESC,state,city,category LIMIT 5;
-- P23 | Medium | Which five states have the highest delivered sales across categories?
SELECT state,SUM(total_amount) AS amount FROM analytics_sales_by_state_category GROUP BY state ORDER BY amount DESC,state LIMIT 5;
-- P24 | Medium | What are the delivered order totals per category across states?
SELECT category,SUM(order_count) AS orders FROM analytics_sales_by_state_category GROUP BY category ORDER BY orders DESC,category;
-- P25 | Medium | How many delivered units were sold per category nationally?
SELECT category,SUM(units) AS units FROM analytics_sales_by_state_category GROUP BY category ORDER BY units DESC,category;
-- P26 | Medium | Which five brands had the most delivered orders?
SELECT brand,order_count FROM analytics_sales_by_brand ORDER BY order_count DESC,brand LIMIT 5;
-- P27 | Medium | What is the delivered average order amount by category in Haryana?
SELECT category,ROUND(total_amount/NULLIF(order_count,0),2) AS average_amount FROM analytics_sales_by_state_category WHERE state='Haryana' ORDER BY average_amount DESC,category;
-- P28 | Medium | Which five state and payment combinations have the most delivered orders?
SELECT state,payment_mode,order_count FROM analytics_sales_by_state_payment ORDER BY order_count DESC,state,payment_mode LIMIT 5;
-- P29 | Medium | How many delivered orders were placed in each year across states?
SELECT LEFT(order_month,4) AS order_year,SUM(order_count) AS orders FROM analytics_sales_by_state_month GROUP BY LEFT(order_month,4) ORDER BY order_year;
-- P30 | Medium | What is the national delivered total and units by product category from product name aggregates?
SELECT category,SUM(units) AS units,SUM(total_amount) AS amount FROM analytics_sales_by_product GROUP BY category ORDER BY amount DESC,category;
-- P31 | Advanced | Which category has the highest positive month-over-month delivered net sales growth?
WITH m AS (SELECT category,order_month,total_amount,LAG(total_amount) OVER (PARTITION BY category ORDER BY order_month) AS previous_amount,LAG(order_month) OVER (PARTITION BY category ORDER BY order_month) AS previous_month FROM analytics_sales_by_category_month) SELECT category,order_month,total_amount,previous_amount,ROUND(100*(total_amount-previous_amount)/NULLIF(previous_amount,0),2) AS growth_pct FROM m WHERE previous_amount IS NOT NULL AND TIMESTAMPDIFF(MONTH,STR_TO_DATE(CONCAT(previous_month,'-01'),'%Y-%m-%d'),STR_TO_DATE(CONCAT(order_month,'-01'),'%Y-%m-%d'))=1 AND total_amount>previous_amount ORDER BY growth_pct DESC,category,order_month LIMIT 1;
-- P32 | Advanced | Which three categories rank highest by delivered net sales in each state?
WITH ranked AS (SELECT state,category,total_amount,ROW_NUMBER() OVER (PARTITION BY state ORDER BY total_amount DESC,category) AS category_rank FROM analytics_sales_by_state_category) SELECT state,category,total_amount,category_rank FROM ranked WHERE category_rank<=3 ORDER BY state,category_rank LIMIT 9;
-- P33 | Advanced | Which three brands contribute the largest share of delivered net sales?
SELECT brand,total_amount,ROUND(100*total_amount/SUM(total_amount) OVER (),2) AS sales_share_pct FROM analytics_sales_by_brand ORDER BY total_amount DESC,brand LIMIT 3;
-- P34 | Advanced | What is the change in monthly Haryana delivered sales in the first five recorded months?
WITH x AS (SELECT order_month,total_amount,LAG(total_amount) OVER (ORDER BY order_month) AS previous_amount FROM analytics_sales_by_state_month WHERE state='Haryana') SELECT order_month,total_amount,previous_amount,total_amount-previous_amount AS change_amount FROM x ORDER BY order_month LIMIT 5;
-- P35 | Advanced | Which five category and payment combinations have the highest delivered average order amount?
SELECT category,payment_mode,order_count,ROUND(total_amount/NULLIF(order_count,0),2) AS average_amount FROM analytics_sales_by_category_payment ORDER BY average_amount DESC,category,payment_mode LIMIT 5;
-- P36 | Advanced | Which five cities have the largest delivered order totals across categories?
SELECT state,city,SUM(order_count) AS orders FROM analytics_sales_by_city_category GROUP BY state,city ORDER BY orders DESC,state,city LIMIT 5;
-- P37 | Advanced | Which categories have above-average delivered net sales across categories?
WITH totals AS (SELECT category,SUM(total_amount) AS amount FROM analytics_sales_by_state_category GROUP BY category) SELECT category,amount FROM totals WHERE amount>(SELECT AVG(amount) FROM totals) ORDER BY amount DESC,category;
-- P38 | Advanced | Which five product names contribute most delivered net sales within Electronics?
SELECT product_name,total_amount,ROUND(100*total_amount/SUM(total_amount) OVER (PARTITION BY category),2) AS category_share_pct FROM analytics_sales_by_product WHERE category='Electronics' ORDER BY total_amount DESC,product_name LIMIT 5;
-- P39 | Advanced | Which state had the largest increase in delivered net sales from 2024 to 2025?
WITH y AS (SELECT state,LEFT(order_month,4) AS yr,SUM(total_amount) AS amount FROM analytics_sales_by_state_month WHERE order_month LIKE '2024-%' OR order_month LIKE '2025-%' GROUP BY state,LEFT(order_month,4)), t AS (SELECT state,SUM(CASE WHEN yr='2024' THEN amount ELSE 0 END) AS year_2024,SUM(CASE WHEN yr='2025' THEN amount ELSE 0 END) AS year_2025 FROM y GROUP BY state) SELECT state,year_2024,year_2025,year_2025-year_2024 AS increase_amount FROM t ORDER BY increase_amount DESC,state LIMIT 1;
-- P40 | Advanced | Which five cities have the highest share of delivered state category sales in Electronics?
SELECT state,city,total_amount,ROUND(100*total_amount/SUM(total_amount) OVER (PARTITION BY state,category),2) AS state_category_share_pct FROM analytics_sales_by_city_category WHERE category='Electronics' ORDER BY state_category_share_pct DESC,state,city LIMIT 5;
