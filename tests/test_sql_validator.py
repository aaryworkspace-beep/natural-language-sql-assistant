import pytest
from mcp_server.sql_validator import SQLValidationError, validate_query, validate_table_name

@pytest.mark.parametrize('query', [
    'SELECT * FROM analytics_sales_monthly',
    'SELECT a.order_status, COUNT(*) FROM analytics_sales_monthly a JOIN analytics_sales_by_state b ON a.order_status=b.order_status GROUP BY a.order_status',
    'WITH x AS (SELECT * FROM analytics_sales_monthly), y AS (SELECT * FROM x) SELECT COUNT(*) FROM y',
    'SELECT order_month, ROW_NUMBER() OVER (ORDER BY order_month) AS n FROM analytics_sales_monthly LIMIT 3',
    'SELECT * FROM indian_ecommerce_db.analytics_inventory LIMIT 10 OFFSET 5',
    'SELECT * FROM analytics_sales_monthly UNION ALL SELECT * FROM analytics_sales_monthly LIMIT 2',
    'WITH sales AS (SELECT * FROM analytics_inventory) SELECT * FROM sales',
])
def test_accepts_safe_queries(query):
    assert validate_query(query)

@pytest.mark.parametrize('query', [
    '', 'DELETE FROM sales', 'UPDATE sales SET Quantity=0', 'INSERT INTO sales VALUES (1)',
    'DROP TABLE sales', 'ALTER TABLE sales DROP COLUMN Rating', 'CREATE TABLE x (id INT)',
    'TRUNCATE TABLE sales', 'SELECT 1; DELETE FROM sales', 'SELECT * FROM mysql.user',
    'SELECT * FROM ecommerce_db.orders', 'SELECT * FROM unknown_table',
    'WITH sales AS (SELECT * FROM mysql.user) SELECT * FROM sales',
    'SELECT * FROM sales WHERE Order_ID IN (SELECT Order_ID FROM ecommerce_db.orders)',
    'SELECT * FROM sales FOR UPDATE', 'SELECT * FROM sales FOR SHARE',
    'SELECT * FROM sales LOCK IN SHARE MODE', "SELECT * FROM sales INTO OUTFILE '/tmp/out'",
    "SELECT * FROM sales INTO DUMPFILE '/tmp/out'", 'SELECT 1 INTO @x', 'SELECT @x:=1',
    'SELECT SLEEP(5)', "SELECT LOAD_FILE('/etc/passwd')", 'SELECT GET_LOCK(\'x\', 1)',
    'SELECT mysql.abs(-1)', 'SELECT custom_udf(1)', 'SELECT /*!50000 SLEEP(1) */ 1',
    'SELECT /*+ MAX_EXECUTION_TIME(0) */ 1', 'SELECT 1 -- hidden', 'SELECT 1 # hidden',
    'SELECT * FROM JSON_TABLE("x", "$" COLUMNS(x INT PATH "$")) j',
    'SELECT * FROM sales LIMIT @n',
])
def test_rejects_unsafe_queries(query):
    with pytest.raises(SQLValidationError): validate_query(query)

@pytest.mark.parametrize('name', ['sales; DROP TABLE sales', 'mysql.user', 'Sales', '', 'sales`', None])
def test_bad_table_names(name):
    with pytest.raises(SQLValidationError): validate_table_name(name)

def test_caps_top_level_results_and_preserves_offset():
    assert 'LIMIT 1001' in validate_query('SELECT * FROM analytics_sales_monthly')
    assert 'LIMIT 1001 OFFSET 8' in validate_query('SELECT * FROM analytics_sales_monthly LIMIT 5000 OFFSET 8')
    assert 'LIMIT 5' in validate_query('SELECT * FROM analytics_sales_monthly LIMIT 5')
