"""Shared settings for the Indian dataset pipeline."""
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data' / 'indian' / 'raw'
PROCESSED = ROOT / 'data' / 'indian' / 'processed'
DATABASE = 'indian_ecommerce_db'
TABLES = ('customers', 'products', 'sales')
KEYS = {'customers': 'Customer_ID', 'products': 'Product_ID', 'sales': 'Order_ID'}
EXPECTED = {'customers': 40000, 'products': 2000, 'sales': 250000}
OPTIONAL = {'sales': {'Coupon_Code', 'Rating', 'Review_Text'}}

def connection_config():
    load_dotenv(ROOT / '.env', override=False)
    if 'MYSQL_USER' not in os.environ or 'MYSQL_PASSWORD' not in os.environ:
        raise ValueError('Set MYSQL_USER and MYSQL_PASSWORD (which may be empty) in the environment or .env')
    return {'host': os.getenv('MYSQL_HOST', '127.0.0.1'), 'port': int(os.getenv('MYSQL_PORT', '3306')), 'user': os.environ['MYSQL_USER'], 'password': os.environ['MYSQL_PASSWORD'], 'charset': 'utf8mb4', 'connection_timeout': 10}
