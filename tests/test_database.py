import json
from pathlib import Path
import mysql.connector
import pytest
from mcp_server import database, tools
from mcp_server.config import ROOT, DATABASE, get_settings

from scripts.test_business_queries import read_queries

FIXTURE = read_queries()

@pytest.mark.parametrize('benchmark', FIXTURE, ids=[q['id'] for q in FIXTURE])
def test_original_benchmarks_rejected_at_privacy_boundary(benchmark):
    response = tools.execute_query(benchmark['sql'])
    assert not response['ok'] and response['error']['code'] == 'invalid_request'

def test_result_cap_and_truncation():
    result = database.execute_query('SELECT a.order_month FROM analytics_sales_monthly a CROSS JOIN analytics_sales_monthly b ORDER BY a.order_month')
    assert result['row_count'] == 1000 and result['truncated'] is True
    assert len(result['rows']) == 1000
    assert database.execute_query('SELECT order_month FROM analytics_sales_monthly ORDER BY order_month LIMIT 5')['truncated'] is False

def test_reader_has_only_target_select_and_cannot_write_or_read_brazil():
    settings = get_settings()
    conn = mysql.connector.connect(host=settings.host, port=settings.port, user=settings.user, password=settings.password, database=DATABASE)
    cur = conn.cursor()
    try:
        cur.execute('SHOW GRANTS FOR CURRENT_USER()')
        grants = [row[0] for row in cur.fetchall()]
        assert sum('GRANT SELECT' in grant and 'analytics_' in grant for grant in grants) == 16
        assert not any('indian_ecommerce_db`.*' in grant for grant in grants)
        assert all('ALL PRIVILEGES' not in grant and 'UPDATE' not in grant and 'ecommerce_db`.*' not in grant.replace('indian_ecommerce_db`.*', '') for grant in grants)
        with pytest.raises(mysql.connector.Error) as denied:
            cur.execute('UPDATE sales SET Quantity=Quantity WHERE 1=0')
        assert denied.value.errno in (1044, 1045, 1142, 1143)
        for table, column in [('customers', 'Customer_Name'), ('customers', 'Email'), ('customers', 'Phone'), ('customers', 'Date_of_Birth'), ('sales', 'Review_Text'), ('sales', 'Customer_ID')]:
            with pytest.raises(mysql.connector.Error) as denied:
                cur.execute(f'SELECT `{column}` FROM `{table}` LIMIT 1')
            assert denied.value.errno in (1044, 1045, 1142, 1143)
        with pytest.raises(mysql.connector.Error) as other:
            cur.execute('SELECT COUNT(*) FROM ecommerce_db.orders')
        assert other.value.errno in (1044, 1045, 1142, 1143)
    finally:
        conn.rollback(); cur.close(); conn.close()

def test_database_connection_failure_is_sanitized(monkeypatch):
    monkeypatch.setenv('MCP_DB_PORT', '1')
    result = tools.execute_query('SELECT COUNT(*) FROM analytics_inventory')
    assert not result['ok'] and result['error']['code'] == 'database_error'
    assert get_settings().password not in json.dumps(result)

def test_server_enforced_timeout(monkeypatch):
    monkeypatch.setenv('MCP_QUERY_TIMEOUT_MS', '30')
    result = tools.execute_query('SELECT SUM(a.total_amount * b.total_amount) FROM analytics_sales_monthly a CROSS JOIN analytics_sales_monthly b CROSS JOIN analytics_sales_monthly c')
    assert not result['ok'] and result['error']['mysql_error_code'] == 3024
