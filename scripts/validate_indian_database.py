"""Validate the Indian database and generate reports from actual MySQL results."""
import csv
import json
from datetime import datetime, timezone
import mysql.connector
from indian_config import ROOT, PROCESSED, DATABASE, TABLES, KEYS, EXPECTED, connection_config
from clean_indian_dataset import sha

def main():
    manifest = json.loads((PROCESSED / 'cleaning_manifest.json').read_text())
    conn = mysql.connector.connect(**connection_config(), database=DATABASE)
    cur = conn.cursor()
    issues = []
    report = ['# Indian e-commerce database validation', '', f'Generated: {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S UTC}', '', 'Currency is not specified in the supplied dataset files. Values are reported in source units.', '', '## Row counts and primary keys', '', '| Table | Processed rows | Expected | Database | Duplicate primary keys |', '| --- | ---: | ---: | ---: | ---: |']
    schema = ['# Indian e-commerce database schema', '', '```mermaid', 'erDiagram', '    customers ||--o{ sales : places', '    products ||--o{ sales : includes', '    customers {', '        varchar Customer_ID PK', '    }', '    products {', '        varchar Product_ID PK', '    }', '    sales {', '        varchar Order_ID PK', '        varchar Customer_ID FK', '        varchar Product_ID FK', '    }', '```', '', 'The sales table preserves source customer geography and age as recorded on each sale. Monetary currency is unspecified.', '']
    try:
        for name in TABLES:
            file = PROCESSED / f'{name}.csv'
            if sha(file) != manifest[name]['processed_sha256']: raise ValueError(f'{name}: processed file changed since cleaning')
            with file.open(encoding='utf-8', newline='') as f:
                reader = csv.reader(f); columns = next(reader); processed = sum(1 for _ in reader)
            cur.execute(f'SELECT COUNT(*), COUNT(*) - COUNT(DISTINCT `{KEYS[name]}`) FROM `{name}`')
            actual, duplicate = cur.fetchone()
            if actual != processed or actual != EXPECTED[name] or duplicate: issues.append(f'{name}: counts or primary key mismatch')
            report.append(f'| {name} | {processed:,} | {EXPECTED[name]:,} | {actual:,} | {duplicate:,} |')
            cur.execute('SELECT COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE, COLUMN_KEY, COLUMN_COMMENT FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s ORDER BY ORDINAL_POSITION', (DATABASE, name))
            metadata = cur.fetchall()
            schema += [f'## {name}', '', '| Column | Type | Nullable | Key | Meaning |', '| --- | --- | --- | --- | --- |']
            schema += [f'| {c} | {typ} | {nullable} | {key or "—"} | {comment} |' for c, typ, nullable, key, comment in metadata]
            schema.append('')
            cur.execute('SELECT ' + ', '.join(f'SUM(`{c}` IS NULL)' for c in columns) + f' FROM `{name}`')
            nulls = dict(zip(columns, (int(x or 0) for x in cur.fetchone()), strict=True))
            for c in columns:
                if nulls[c] != manifest[name]['missing'].get(c, 0): issues.append(f'{name}.{c}: NULL count mismatch')
            manifest[name]['database_null_counts'] = nulls
        report += ['', '## Foreign keys', '', '| Relationship | Unmatched rows |', '| --- | ---: |']
        for col, parent in [('Customer_ID', 'customers'), ('Product_ID', 'products')]:
            cur.execute(f'SELECT COUNT(*) FROM sales s LEFT JOIN `{parent}` p ON s.`{col}`=p.`{col}` WHERE p.`{col}` IS NULL')
            n = cur.fetchone()[0]
            if n: issues.append(f'sales.{col}: {n} unmatched rows')
            report.append(f'| sales.{col} → {parent}.{col} | {n:,} |')
        cur.execute("SELECT TABLE_NAME, CONSTRAINT_NAME, COLUMN_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME FROM information_schema.KEY_COLUMN_USAGE WHERE TABLE_SCHEMA=%s AND REFERENCED_TABLE_NAME IS NOT NULL ORDER BY CONSTRAINT_NAME", (DATABASE,))
        fks = cur.fetchall()
        expected_fk = {('sales', 'Customer_ID', 'customers', 'Customer_ID'), ('sales', 'Product_ID', 'products', 'Product_ID')}
        if {(t,c,rt,rc) for t,_,c,rt,rc in fks} != expected_fk: issues.append('Foreign key constraints differ from expected')
        report += ['', 'Declared foreign key constraints: ' + ', '.join(f'`{n}`' for _,n,_,_,_ in fks) + '.', '', '## Null counts', '', '| Table | Column | Source blanks | SQL NULL |', '| --- | --- | ---: | ---: |']
        for name in TABLES:
            for col, count in manifest[name]['missing'].items():
                report.append(f"| {name} | {col} | {count:,} | {manifest[name]['database_null_counts'][col]:,} |")
        report += ['', 'All other inspected columns had zero source blanks and SQL NULLs.', '', '## Indexes and constraints', '', '| Table | Index | Unique | Columns |', '| --- | --- | --- | --- |']
        cur.execute('SELECT TABLE_NAME, INDEX_NAME, NON_UNIQUE, GROUP_CONCAT(COLUMN_NAME ORDER BY SEQ_IN_INDEX SEPARATOR ", ") FROM information_schema.STATISTICS WHERE TABLE_SCHEMA=%s GROUP BY TABLE_NAME, INDEX_NAME, NON_UNIQUE ORDER BY TABLE_NAME, INDEX_NAME', (DATABASE,))
        indexes = cur.fetchall()
        expected_indexes = {'idx_customer_geography','idx_customer_city','idx_customer_pincode','idx_customer_registration','idx_customer_tier','idx_product_category','idx_product_brand','idx_product_price','idx_sales_date','idx_sales_delivery','idx_sales_geography','idx_sales_city','idx_sales_payment','idx_sales_status','idx_sales_amount'}
        names = {row[1] for row in indexes}
        if not expected_indexes.issubset(names): issues.append(f'Missing indexes: {sorted(expected_indexes-names)}')
        primary_tables = {t for t,n,nonunique,cols in indexes if n == 'PRIMARY' and nonunique == 0 and cols == KEYS[t]}
        if primary_tables != set(TABLES): issues.append('Primary key definitions differ from expected')
        report += [f'| {t} | {n} | {"yes" if nonunique == 0 else "no"} | {cols} |' for t,n,nonunique,cols in indexes]
        report += ['', '## Sample queries', '']
        queries = [
            ('Sales joined to customers and products', 'SELECT COUNT(*) AS joined_rows, SUM(s.Total_Amount) AS total_amount FROM sales s JOIN customers c ON s.Customer_ID=c.Customer_ID JOIN products p ON s.Product_ID=p.Product_ID'),
            ('Sales by payment mode', 'SELECT Payment_Mode, COUNT(*) AS orders FROM sales GROUP BY Payment_Mode ORDER BY orders DESC'),
            ('Source total amount range', 'SELECT MIN(Total_Amount), MAX(Total_Amount), SUM(Total_Amount < 0) FROM sales'),
        ]
        for label, sql in queries:
            cur.execute(sql); rows = cur.fetchall(); headers = [d[0] for d in cur.description]
            report += [f'### {label}', '', '```sql', sql + ';', '```', '', '| ' + ' | '.join(headers) + ' |', '| ' + ' | '.join('---' for _ in headers) + ' |']
            report += ['| ' + ' | '.join(str(x) for x in row) + ' |' for row in rows]; report.append('')
        cur.execute('SELECT SUM(Rating IS NULL), SUM(Rating = 0), SUM(Total_Amount < 0) FROM sales')
        null_ratings, zero_ratings, negatives = cur.fetchone()
        if int(negatives) != manifest['sales']['negative_total_amount_rows']: issues.append('Negative total count differs from source')
        report += [f'NULL ratings: {null_ratings:,}; zero ratings: {zero_ratings:,}. Negative total amounts retained from the source: {negatives:,}.', '', '## Cleaning', '', 'All source records were retained. Blank coupon codes, ratings and review text are imported as SQL NULL. Dates, times, numeric formats, primary keys and source foreign-key matches were validated before import. Original IDs and source numeric values were preserved.', '', 'Validation issues: ' + ('; '.join(issues) if issues else 'none detected.'), '']
        (ROOT / 'docs' / 'indian_database_report.md').write_text('\n'.join(report), encoding='utf-8')
        dictionary = ROOT / 'docs' / 'indian_database_schema.md'
        marker = '## Delivered-order analytics views'
        if dictionary.exists():
            _, heading, notes = dictionary.read_text(encoding='utf-8').partition(marker)
            if heading:
                schema.append(heading + notes)
        dictionary.write_text('\n'.join(schema), encoding='utf-8')
        if issues: raise RuntimeError('; '.join(issues))
        print('Validation passed; database report and schema dictionary written.', flush=True)
    finally:
        cur.close(); conn.close()

if __name__ == '__main__': main()
