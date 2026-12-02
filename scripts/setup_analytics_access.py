"""Create fixed aggregate views, then narrow the existing MCP reader's grants."""
import os
from pathlib import Path
import mysql.connector

ROOT = Path(__file__).resolve().parents[1]
VIEWS = ('analytics_sales_monthly', 'analytics_sales_by_state', 'analytics_sales_by_category',
         'analytics_sales_by_payment', 'analytics_sales_by_coupon', 'analytics_sales_by_rating',
         'analytics_customer_tiers', 'analytics_inventory')

def main():
    if 'MYSQL_USER' not in os.environ or 'MYSQL_PASSWORD' not in os.environ:
        raise RuntimeError('Set administrative MYSQL_USER and MYSQL_PASSWORD in the environment')
    conn = mysql.connector.connect(host=os.getenv('MYSQL_HOST', '127.0.0.1'), port=int(os.getenv('MYSQL_PORT', '3306')), user=os.environ['MYSQL_USER'], password=os.environ['MYSQL_PASSWORD'], database='indian_ecommerce_db')
    cur = conn.cursor()
    try:
        placeholders = ','.join(['%s'] * len(VIEWS))
        cur.execute(f'SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA=%s AND TABLE_NAME IN ({placeholders})', ('indian_ecommerce_db', *VIEWS))
        existing = [row[0] for row in cur.fetchall()]
        if existing: raise RuntimeError(f'Refusing to overwrite existing views or tables: {existing}')
        cur.execute("SHOW GRANTS FOR 'ecommerce_reader'@'localhost'")
        grants = [row[0] for row in cur.fetchall()]
        has_old_grant = any('GRANT SELECT ON `indian_ecommerce_db`.*' in grant for grant in grants)
        if not (len(grants) == 1 and 'GRANT USAGE ON *.*' in grants[0]) and not (len(grants) == 2 and has_old_grant):
            raise RuntimeError('Reader grants differ from expected; inspect them before changing permissions')
        sql = (ROOT / 'database/indian/analytics_views.sql').read_text(encoding='utf-8')
        sql = '\n'.join(line for line in sql.splitlines() if not line.strip().startswith('--'))
        for statement in sql.split(';'):
            if statement.strip(): cur.execute(statement)
        for view in VIEWS:
            cur.execute(f"GRANT SELECT ON `indian_ecommerce_db`.`{view}` TO 'ecommerce_reader'@'localhost'")
        if has_old_grant:
            cur.execute("REVOKE SELECT ON `indian_ecommerce_db`.* FROM 'ecommerce_reader'@'localhost'")
        print(f'Created {len(VIEWS)} aggregate views and restricted the reader to those views.')
    finally:
        cur.close(); conn.close()

if __name__ == '__main__': main()
