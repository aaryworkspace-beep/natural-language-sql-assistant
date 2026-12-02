import json
import pytest
from mcp_server import tools
from mcp_server.config import ROOT

VIEWS = ['analytics_sales_by_state_category', 'analytics_sales_by_city_category',
         'analytics_sales_by_state_month', 'analytics_sales_by_category_month',
         'analytics_sales_by_state_payment', 'analytics_sales_by_category_payment',
         'analytics_sales_by_product', 'analytics_sales_by_brand']

@pytest.mark.parametrize('view', VIEWS)
def test_complete_delivered_groups_above_minimum(view):
    result = tools.execute_query(f'SELECT COUNT(*) AS cells, SUM(order_count) AS orders, MIN(order_count) AS minimum FROM {view}')
    assert result['ok'], result
    cells, orders, minimum = result['data']['rows'][0]
    assert cells > 0 and int(orders) == 200139 and minimum >= 30
    schema = tools.describe_table(view)
    columns = {c['name'].lower() for c in schema['data']['columns']}
    assert not columns & {'customer_id','order_id','product_id','email','phone','date_of_birth','review_text'}
    assert {'order_count', 'order_status', 'total_amount', 'units'} <= columns

def test_unavailable_dimensions_do_not_leak():
    assert not tools.execute_query('SELECT Customer_ID FROM analytics_sales_by_product')['ok']
    assert not tools.execute_query('SELECT state, product_name FROM analytics_sales_by_product')['ok']
    assert not tools.execute_query('SELECT city, payment_mode FROM analytics_sales_by_state_payment')['ok']

def test_each_view_has_fail_closed_distinct_customer_gate():
    source = (ROOT / 'database/indian/multidimensional_views.sql').read_text(encoding='utf-8')
    for view in VIEWS:
        statement = next(s for s in source.split(';') if f'VIEW {view} AS' in s)
        assert "s.Order_Status='Delivered'" in statement
        assert 'NOT EXISTS' in statement
        assert 'COUNT(*)<30 OR COUNT(DISTINCT x.Customer_ID)<30' in statement
        assert 'COUNT(*)>=30 AND COUNT(DISTINCT s.Customer_ID)>=30' in statement

BENCHMARKS = json.loads((ROOT / 'tests/fixtures/privacy_sql_benchmark.json').read_text(encoding='utf-8'))['benchmarks']

@pytest.mark.parametrize('benchmark', BENCHMARKS, ids=[q['id'] for q in BENCHMARKS])
def test_privacy_benchmark_results(benchmark):
    answer = tools.execute_query(benchmark['sql'])
    assert answer['ok'], answer
    assert not answer['data']['truncated']
    assert answer['data']['columns'] == benchmark['expected_result']['columns']
    assert answer['data']['rows'] == benchmark['expected_result']['rows']
