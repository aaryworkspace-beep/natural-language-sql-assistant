"""Validate imported records and generate the database report and data dictionary."""
import csv
import json
from datetime import datetime, timezone
import mysql.connector
from dataset_config import ROOT, PROCESSED, FILES, KEYS, FOREIGN, connection_config

def main():
    conn = mysql.connector.connect(**connection_config(), database='ecommerce_db')
    cur = conn.cursor()
    report = ['# Database validation report', '', f'Generated: {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S UTC}', '', '## Row counts and duplicates', '', '| Table | Processed rows | Database rows | Duplicate source records | Primary key duplicates |', '| --- | ---: | ---: | ---: | ---: |']
    issues = []
    dictionary = ['# Database schema', '', '```mermaid', 'erDiagram', '    customers ||--o{ orders : places', '    orders ||--o{ order_items : contains', '    products ||--o{ order_items : includes', '    sellers ||--o{ order_items : sells', '    orders ||--o{ order_payments : paid_by', '    orders ||--o{ order_reviews : has', '    product_category_translation |o..o{ products : translates', '    geolocation {', '        bigint geolocation_id PK', '        char geolocation_zip_code_prefix', '    }', '```', '', 'The dotted translation relationship is descriptive, not a foreign key: two categories in the source lack translations. Geolocation is an independent collection of observations; postal prefixes are not unique.', '']
    cleaning = json.loads((PROCESSED / 'cleaning_summary.json').read_text())
    try:
        for table, filename in FILES.items():
            with (PROCESSED / filename).open(newline='', encoding='utf-8') as stream:
                reader = csv.reader(stream)
                columns = next(reader)
                expected = sum(1 for _ in reader)
            cur.execute(f'SELECT COUNT(*) FROM `{table}`')
            actual = cur.fetchone()[0]
            if expected != actual:
                issues.append(f'{table}: row count {actual} differs from {expected}')
            keys = KEYS.get(table, ['geolocation_id'])
            distinct = ','.join(f'`{c}`' for c in keys)
            cur.execute(f'SELECT COUNT(*) - COUNT(DISTINCT {distinct}) FROM `{table}`')
            pk_duplicates = cur.fetchone()[0]
            # Exact source-field duplicates in the database, including nullable fields.
            grouped = ','.join(f'`{c}`' for c in columns)
            cur.execute(f'SELECT COALESCE(SUM(n-1),0) FROM (SELECT COUNT(*) n FROM `{table}` GROUP BY {grouped} HAVING COUNT(*) > 1) d')
            duplicates = cur.fetchone()[0]
            report.append(f'| {table} | {expected:,} | {actual:,} | {duplicates:,} | {pk_duplicates:,} |')
            if pk_duplicates or duplicates:
                issues.append(f'{table}: {pk_duplicates} duplicate keys, {duplicates} duplicate rows')
            cur.execute("SELECT COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE, COLUMN_KEY, COLUMN_COMMENT FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s ORDER BY ORDINAL_POSITION", ('ecommerce_db', table))
            metadata = cur.fetchall()
            dictionary.extend([f'## {table}', '', '| Column | Type | Nullable | Key | Meaning |', '| --- | --- | --- | --- | --- |'])
            for col, typ, nullable, key, comment in metadata:
                dictionary.append(f'| {col} | {typ} | {nullable} | {key or "—"} | {comment} |')
            dictionary.append('')
            cur.execute('SELECT ' + ','.join(f'SUM(`{c}` IS NULL)' for c in columns) + f' FROM `{table}`')
            nulls = cur.fetchone()
            report.extend([])
            cleaning['tables'][table]['database_null_counts'] = dict(zip(columns, [int(v or 0) for v in nulls]))
        report.extend(['', '## Foreign key integrity', '', '| Relationship | Unmatched rows |', '| --- | ---: |'])
        for source, column, target, target_column in FOREIGN:
            cur.execute(f'SELECT COUNT(*) FROM `{source}` s LEFT JOIN `{target}` t ON s.`{column}`=t.`{target_column}` WHERE s.`{column}` IS NOT NULL AND t.`{target_column}` IS NULL')
            count = cur.fetchone()[0]
            report.append(f'| {source}.{column} → {target}.{target_column} | {count} |')
            if count: issues.append(f'{source}.{column}: {count} unmatched')
        report.extend(['', '## Missing values', '', '| Table | Column | SQL NULL count |', '| --- | --- | ---: |'])
        for table, stats in cleaning['tables'].items():
            for col, count in stats['database_null_counts'].items():
                if count: report.append(f'| {table} | {col} | {count:,} |')
        report.extend(['', '## Monetary values (BRL)', '', '| Field | Minimum | Maximum | Negative values |', '| --- | ---: | ---: | ---: |'])
        for table, col in [('order_items','price'),('order_items','freight_value'),('order_payments','payment_value')]:
            cur.execute(f'SELECT MIN({col}), MAX({col}), SUM({col}<0) FROM {table}')
            low, high, negative = cur.fetchone()
            report.append(f'| {table}.{col} | {low} | {high} | {negative} |')
            if negative: issues.append(f'{table}.{col}: negative values')
        report.extend(['', '## Order statuses', '', '| Status | Orders |', '| --- | ---: |'])
        cur.execute('SELECT order_status, COUNT(*) FROM orders GROUP BY order_status ORDER BY COUNT(*) DESC')
        report.extend(f'| {status} | {count:,} |' for status, count in cur.fetchall())
        report.extend(['', '## Timestamp ranges', '', '| Field | Earliest | Latest |', '| --- | --- | --- |'])
        for table, col in [('orders','order_purchase_timestamp'),('orders','order_approved_at'),('orders','order_delivered_carrier_date'),('orders','order_delivered_customer_date'),('orders','order_estimated_delivery_date'),('order_items','shipping_limit_date'),('order_reviews','review_creation_date'),('order_reviews','review_answer_timestamp')]:
            cur.execute(f'SELECT MIN({col}), MAX({col}) FROM {table}')
            low, high = cur.fetchone()
            report.append(f'| {table}.{col} | {low} | {high} |')
        cur.execute('SELECT COUNT(*), COALESCE(SUM(i.price),0) FROM orders o JOIN order_items i ON o.order_id=i.order_id JOIN customers c ON o.customer_id=c.customer_id')
        joined, value = cur.fetchone()
        cur.execute('SELECT COUNT(*) FROM order_items i JOIN products p ON i.product_id=p.product_id JOIN sellers s ON i.seller_id=s.seller_id')
        item_join = cur.fetchone()[0]
        report.extend(['', '## Sample JOIN checks', '', '```sql', 'SELECT COUNT(*), COALESCE(SUM(i.price), 0)', 'FROM orders o JOIN order_items i ON o.order_id = i.order_id', 'JOIN customers c ON o.customer_id = c.customer_id;', '```', f'Result: {joined:,} item rows; total item price BRL {value}.', '', '```sql', 'SELECT COUNT(*) FROM order_items i', 'JOIN products p ON i.product_id = p.product_id', 'JOIN sellers s ON i.seller_id = s.seller_id;', '```', f'Result: {item_join:,} rows.', '', '## Cleaning and import', '', 'The import committed in one transaction after confirming the target tables were empty. Raw CSV files were not changed. Empty fields are represented as SQL NULL; ZIP prefixes are padded to five digits. Geolocation duplicates were removed before import.', '', '| Table | Raw rows | Processed rows | Duplicates removed | ZIP values padded |', '| --- | ---: | ---: | ---: | ---: |'])
        for table, stats in cleaning['tables'].items():
            report.append(f"| {table} | {stats['input_rows']:,} | {stats['output_rows']:,} | {stats['duplicates_removed']:,} | {sum(stats['zip_prefixes_padded'].values()):,} |")
        report.extend(['', f"Untranslated categories (product rows): {cleaning['untranslated_product_categories']}", '', 'Validation issues: ' + ('; '.join(issues) if issues else 'none detected.'), ''])
        (ROOT / 'docs' / 'database_report.md').write_text('\n'.join(report), encoding='utf-8')
        (ROOT / 'docs' / 'database_schema.md').write_text('\n'.join(dictionary), encoding='utf-8')
        if issues:
            raise RuntimeError('; '.join(issues))
        print('Validation complete: docs/database_report.md and docs/database_schema.md', flush=True)
    finally:
        cur.close()
        conn.close()

if __name__ == '__main__':
    main()
