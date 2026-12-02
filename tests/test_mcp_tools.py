import json
import pytest
from mcp_server import tools
from mcp_server.config import get_settings

def test_schema_tools():
    assert len(tools.list_tables()['data']['tables']) == 16
    sales = tools.describe_table('analytics_sales_monthly')['data']
    assert {'order_month', 'order_status', 'order_count', 'total_amount'} <= {c['name'] for c in sales['columns']}
    assert len(tools.get_database_schema()['data']['tables']) == 16
    assert tools.get_table_relationships()['data']['relationships'] == []

def test_sample_query_and_context():
    sample = tools.get_sample_data('analytics_inventory')
    assert sample['ok'] and sample['data']['row_count'] == 5
    assert 'untrusted' in sample['data']['untrusted_data_notice']
    assert tools.execute_query('SELECT SUM(order_count) AS n FROM analytics_sales_monthly')['data']['rows'] == [['250000']]
    context = tools.get_business_context()['data']['content']
    assert 'unspecified' in context and 'negative' in context.lower() and 'NULL' in context
    assert get_settings().password not in json.dumps(sample)

@pytest.mark.parametrize('name,limit', [('sales; DROP TABLE sales',5), ('mysql.user',5), ('sales',0), ('sales',1001), ('sales',True)])
def test_rejects_invalid_sample(name, limit):
    assert tools.get_sample_data(name, limit)['error']['code'] == 'invalid_request'

def test_returns_validation_error_without_sql_execution():
    assert tools.execute_query('DELETE FROM sales')['error']['code'] == 'invalid_request'
