"""Privacy boundaries and serialized result size checks."""
import json
import pytest
from mcp_server import tools
from mcp_server.config import get_response_limit

@pytest.mark.parametrize('sql', [
    'SELECT Customer_ID, Customer_Name, Email, Phone, Date_of_Birth FROM customers',
    'SELECT Review_Text FROM sales',
    'SELECT * FROM indian_ecommerce_db.customers',
    'WITH masked AS (SELECT Customer_Name FROM customers) SELECT * FROM masked',
    'SELECT Customer_ID FROM analytics_sales_monthly',
    'SELECT * FROM information_schema.columns',
])
def test_private_data_not_exposed(sql):
    result = tools.execute_query(sql)
    assert not result['ok']

def test_schema_and_samples_do_not_expose_private_columns():
    forbidden = {'customer_name', 'customer_id', 'email', 'phone', 'date_of_birth', 'pincode', 'review_text', 'order_id', 'product_id'}
    schema = tools.get_database_schema()
    assert schema['ok']
    for item in schema['data']['tables']:
        assert not ({x['name'].lower() for x in item['columns']} & forbidden)
        sample = tools.get_sample_data(item['table'])
        assert sample['ok']
        assert not ({x.lower() for x in sample['data']['columns']} & forbidden)
    assert not tools.get_sample_data('customers')['ok']

def test_aggregate_totals_match_verified_baseline():
    data = tools.execute_query("SELECT SUM(order_count) AS n, SUM(total_amount) AS amount FROM analytics_sales_monthly WHERE order_status = 'Delivered'")
    assert data['ok'] and data['data']['rows'] == [['200139', '4741566354.41']]

def test_configurable_serialized_result_cap(monkeypatch):
    monkeypatch.setenv('MCP_MAX_RESPONSE_BYTES', '2048')
    response = tools.execute_query('SELECT a.order_month, b.order_status FROM analytics_sales_monthly a CROSS JOIN analytics_sales_monthly b')
    assert response['ok'] and response['data']['byte_truncated']
    assert response['data']['truncated']
    assert tools.serialized_result_bytes(response) <= 2048
    assert response['data']['row_count'] == len(response['data']['rows'])

def test_oversized_single_value_is_rejected(monkeypatch):
    monkeypatch.setenv('MCP_MAX_RESPONSE_BYTES', '2048')
    response = tools.execute_query("SELECT '" + 'x' * 5000 + "' AS sample")
    assert response['error']['code'] == 'response_too_large'
    assert tools.serialized_result_bytes(response) <= 2048

@pytest.mark.parametrize('value', ['0', '100000', 'not-an-int'])
def test_invalid_byte_limits_fail_closed(monkeypatch, value):
    monkeypatch.setenv('MCP_MAX_RESPONSE_BYTES', value)
    assert tools.list_tables()['error']['code'] == 'invalid_configuration'
