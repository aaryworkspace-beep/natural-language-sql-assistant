"""Create and import the Indian dataset with a transaction and rerun safeguards."""
import csv
import json
import mysql.connector
from indian_config import ROOT, PROCESSED, DATABASE, TABLES, OPTIONAL, EXPECTED, connection_config
from clean_indian_dataset import sha

def main():
    manifest = json.loads((PROCESSED / 'cleaning_manifest.json').read_text())
    for table in TABLES:
        if manifest[table]['rows'] != EXPECTED[table] or sha(PROCESSED / f'{table}.csv') != manifest[table]['processed_sha256']:
            raise ValueError(f'{table}: processed file or expected row count does not match manifest')
    conn = mysql.connector.connect(**connection_config())
    cur = conn.cursor()
    locked = False
    try:
        cur.execute("SELECT GET_LOCK('indian_ecommerce_import', 0)")
        if cur.fetchone()[0] != 1: raise RuntimeError('Another Indian dataset import is running')
        locked = True
        cur.execute("SET SESSION sql_mode = 'STRICT_ALL_TABLES,NO_ZERO_DATE,NO_ZERO_IN_DATE,ERROR_FOR_DIVISION_BY_ZERO'")
        cur.execute('CREATE DATABASE IF NOT EXISTS indian_ecommerce_db CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_bin')
        cur.execute('USE indian_ecommerce_db')
        cur.execute('SHOW TABLES')
        existing = cur.fetchall()
        if existing:
            raise RuntimeError(f'Refusing import: target database already has tables: {[r[0] for r in existing]}. No existing data was changed.')
        for statement in (ROOT / 'database' / 'indian' / 'schema.sql').read_text(encoding='utf-8').split(';'):
            if statement.strip(): cur.execute(statement)
        conn.commit()
        conn.start_transaction()
        for name in TABLES:
            with (PROCESSED / f'{name}.csv').open(encoding='utf-8', newline='') as stream:
                reader = csv.reader(stream)
                columns = next(reader)
                query = f"INSERT INTO `{name}` ({','.join('`'+c+'`' for c in columns)}) VALUES ({','.join(['%s']*len(columns))})"
                batch, count = [], 0
                for row in reader:
                    batch.append(tuple(None if v == '' and c in OPTIONAL.get(name, set()) else v for c, v in zip(columns, row, strict=True)))
                    if len(batch) == 2000:
                        cur.executemany(query, batch); count += len(batch); batch.clear()
                        if count % 100000 == 0: print(f'{name}: {count:,}', flush=True)
                if batch: cur.executemany(query, batch); count += len(batch)
                if count != EXPECTED[name]: raise ValueError(f'{name}: imported {count} rows')
                print(f'{name}: {count:,} inserted', flush=True)
        conn.commit()
        print('All rows committed.', flush=True)
    except Exception:
        conn.rollback()
        raise
    finally:
        if locked:
            cur.execute("SELECT RELEASE_LOCK('indian_ecommerce_import')")
            cur.fetchone()
        cur.close(); conn.close()

if __name__ == '__main__': main()
