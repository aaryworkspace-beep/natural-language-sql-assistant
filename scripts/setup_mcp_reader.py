"""Provision the local least-privilege account once, without printing its password."""
import os
from pathlib import Path
import secrets
import mysql.connector

ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = ROOT / '.env'

def main():
    if ENV_FILE.exists():
        raise RuntimeError('.env already exists; refusing to overwrite credentials or account configuration')
    if 'MYSQL_USER' not in os.environ or 'MYSQL_PASSWORD' not in os.environ:
        raise RuntimeError('Set MYSQL_USER and MYSQL_PASSWORD for the administrative connection')
    host = os.getenv('MYSQL_HOST', '127.0.0.1')
    port = int(os.getenv('MYSQL_PORT', '3306'))
    if host not in {'localhost', '127.0.0.1'}:
        raise ValueError('Provision the reader on a local MySQL instance')
    conn = mysql.connector.connect(host=host, port=port, user=os.environ['MYSQL_USER'], password=os.environ['MYSQL_PASSWORD'])
    cur = conn.cursor()
    try:
        cur.execute("SELECT COUNT(*) FROM mysql.user WHERE User = %s", ('ecommerce_reader',))
        if cur.fetchone()[0]: raise RuntimeError('An ecommerce_reader account already exists; refusing to alter it')
        password = secrets.token_urlsafe(32)
        fd = os.open(ENV_FILE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'w', encoding='utf-8') as output:
            output.write(f'MCP_DB_HOST={host}\nMCP_DB_PORT={port}\nMCP_DB_USER=ecommerce_reader\n')
            output.write(f'MCP_DB_PASSWORD={password}\nMCP_QUERY_TIMEOUT_MS=10000\n')
        cur.execute("CREATE USER 'ecommerce_reader'@'localhost' IDENTIFIED BY %s", (password,))
        # Do not grant raw-table access even temporarily. A separate setup step
        # creates approved views and grants the reader access to those only.
        print('Created local reader account and owner-only .env with no data grants; run setup_analytics_access.py next.')
    finally:
        cur.close(); conn.close()

if __name__ == '__main__': main()
