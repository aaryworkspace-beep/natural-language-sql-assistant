"""Provision reviewed, fail-closed multidimensional aggregate views.

Run locally using a trusted administrative account. DDL is not transactional;
the script refuses to replace existing objects and grants only after validation.
"""
import os
from pathlib import Path
import mysql.connector

ROOT = Path(__file__).resolve().parents[1]
VIEWS = ('analytics_sales_by_state_category', 'analytics_sales_by_city_category',
         'analytics_sales_by_state_month', 'analytics_sales_by_category_month',
         'analytics_sales_by_state_payment', 'analytics_sales_by_category_payment',
         'analytics_sales_by_product', 'analytics_sales_by_brand')

def main():
    if 'MYSQL_USER' not in os.environ or 'MYSQL_PASSWORD' not in os.environ:
        raise RuntimeError('Set administrative MYSQL_USER and MYSQL_PASSWORD in the environment')
    conn = mysql.connector.connect(host=os.getenv('MYSQL_HOST', '127.0.0.1'), port=int(os.getenv('MYSQL_PORT', '3306')), user=os.environ['MYSQL_USER'], password=os.environ['MYSQL_PASSWORD'], database='indian_ecommerce_db')
    cur = conn.cursor()
    try:
        cur.execute('SELECT COUNT(*), COUNT(DISTINCT s.Order_ID) FROM sales s JOIN products p ON p.Product_ID=s.Product_ID')
        joined, unique = cur.fetchone()
        cur.execute('SELECT COUNT(*) FROM sales')
        if joined != unique or joined != cur.fetchone()[0]:
            raise RuntimeError('Sales-to-products join is not one-to-one; no views were created')
        cur.execute('SELECT COUNT(*) FROM sales WHERE Order_Status=%s', ('Delivered',))
        delivered = cur.fetchone()[0]
        marks = ','.join(['%s']*len(VIEWS))
        cur.execute(f'SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA=%s AND TABLE_NAME IN ({marks})', ('indian_ecommerce_db', *VIEWS))
        if cur.fetchall(): raise RuntimeError('A target view already exists; refusing to overwrite')
        sql = (ROOT / 'database/indian/multidimensional_views.sql').read_text(encoding='utf-8')
        sql = '\n'.join(line for line in sql.splitlines() if not line.strip().startswith('--'))
        for statement in sql.split(';'):
            if statement.strip(): cur.execute(statement)
        for view in VIEWS:
            cur.execute(f'SELECT COUNT(*), COALESCE(SUM(order_count),0), MIN(order_count) FROM `{view}`')
            cells, count, minimum = cur.fetchone()
            if not cells or count != delivered or minimum < 30:
                raise RuntimeError(f'{view}: privacy gate or completeness check failed; no new grants were issued')
            print(f'{view}: {cells} safe cells; {count} delivered orders represented; minimum {minimum} rows', flush=True)
        for view in VIEWS:
            cur.execute(f"GRANT SELECT ON `indian_ecommerce_db`.`{view}` TO 'ecommerce_reader'@'localhost'")
        print('Granted reader SELECT on the eight verified views.')
    finally:
        cur.close(); conn.close()

if __name__ == '__main__': main()
