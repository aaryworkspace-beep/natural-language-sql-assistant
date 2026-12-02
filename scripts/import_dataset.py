"""Create the target database and transactionally import processed CSV files."""
import csv
import mysql.connector
from dataset_config import ROOT, PROCESSED, FILES, connection_config

def main():
    connection = mysql.connector.connect(**connection_config())
    cursor = connection.cursor()
    try:
        print('Connected to MySQL', flush=True)
        cursor.execute('CREATE DATABASE IF NOT EXISTS ecommerce_db CHARACTER SET utf8mb4 COLLATE utf8mb4_bin')
        cursor.execute('USE ecommerce_db')
        schema = (ROOT / 'database' / 'schema.sql').read_text()
        for statement in schema.split(';'):
            if statement.strip() and not all(line.strip().startswith('--') or not line.strip() for line in statement.splitlines()):
                cursor.execute(statement)
        # Refuse to replace existing data: a successful repeat is a safe no-op.
        counts = {}
        for table in FILES:
            cursor.execute(f'SELECT COUNT(*) FROM `{table}`')
            counts[table] = cursor.fetchone()[0]
        if any(counts.values()):
            raise RuntimeError(f'Target tables are not empty; refusing to overwrite or duplicate records: {counts}')
        connection.commit()
        connection.start_transaction()
        for table, filename in FILES.items():
            with (PROCESSED / filename).open(newline='', encoding='utf-8') as stream:
                reader = csv.reader(stream)
                columns = next(reader)
                sql = f"INSERT INTO `{table}` ({','.join('`'+c+'`' for c in columns)}) VALUES ({','.join(['%s'] * len(columns))})"
                batch = []
                count = 0
                for row in reader:
                    batch.append(tuple(None if value == '' else value for value in row))
                    if len(batch) == 2000:
                        cursor.executemany(sql, batch)
                        count += len(batch)
                        batch.clear()
                        if count % 100000 == 0:
                            print(f'{table}: {count:,} inserted', flush=True)
                if batch:
                    cursor.executemany(sql, batch)
                    count += len(batch)
                print(f'{table}: {count:,} inserted', flush=True)
        connection.commit()
        print('Import committed.', flush=True)
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()

if __name__ == '__main__':
    main()
