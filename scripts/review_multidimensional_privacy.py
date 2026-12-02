"""Summarize candidate aggregate disclosure risks without printing individual rows.

Run with a trusted administrative MySQL account. This review is a diagnostic,
not a proof against reconstruction from arbitrary overlapping marginals.
"""
import json
import pandas as pd
import mysql.connector
from indian_config import connection_config

CANDIDATES = {
    'state_category': (['state', 'category', 'status'], [['state', 'status'], ['category', 'status']]),
    'city_category': (['state', 'city', 'category', 'status'], [['state', 'status'], ['category', 'status']]),
    'state_month': (['state', 'month', 'status'], [['state', 'status'], ['month', 'status']]),
    'category_month': (['category', 'month', 'status'], [['category', 'status'], ['month', 'status']]),
    'state_payment': (['state', 'payment', 'status'], [['state', 'status'], ['payment', 'status']]),
    'category_payment': (['category', 'payment', 'status'], [['category', 'status'], ['payment', 'status']]),
    'product': (['product_id', 'category', 'status'], [['category', 'status']]),
    'brand': (['brand', 'status'], [['status']]),
}

def main():
    conn = mysql.connector.connect(**connection_config(), database='indian_ecommerce_db')
    cur = conn.cursor()
    try:
        cur.execute("SELECT s.State, s.City, DATE_FORMAT(s.Order_Date, '%Y-%m'), s.Order_Status, s.Payment_Mode, p.Category, p.Product_ID, p.Brand, s.Customer_ID FROM sales s JOIN products p ON p.Product_ID=s.Product_ID")
        df = pd.DataFrame(cur.fetchall(), columns=['state', 'city', 'month', 'status', 'payment', 'category', 'product_id', 'brand', 'customer_id'])
    finally:
        cur.close(); conn.close()
    findings = {}
    for name, (dimensions, parents) in CANDIDATES.items():
        for population, source in [('all_statuses', df), ('delivered_only', df[df.status == 'Delivered'])]:
            cells = source.groupby(dimensions, dropna=False).agg(rows=('customer_id', 'size'), customers=('customer_id', 'nunique')).reset_index()
            hidden = cells[(cells['rows'] < 30) | (cells['customers'] < 30)]
            item = {'cells': len(cells), 'min_rows': int(cells.rows.min()), 'min_distinct_customers': int(cells.customers.min()), 'suppressed_cells': len(hidden), 'suppressed_rows': int(hidden.rows.sum()), 'parent_single_suppressed_cells': {}}
            for parent in parents:
                counts = hidden.groupby(parent, dropna=False).size()
                # A known parent total minus all visible children reveals a single
                # hidden cell, regardless of its size. Parent must be exposed.
                item['parent_single_suppressed_cells']['+'.join(parent)] = int((counts == 1).sum())
            findings[name + '_' + population] = item
    print(json.dumps(findings, indent=2))

if __name__ == '__main__': main()
