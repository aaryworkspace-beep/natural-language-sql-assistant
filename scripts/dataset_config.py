"""Shared dataset locations and database configuration."""
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data' / 'raw'
PROCESSED = ROOT / 'data' / 'processed'
FILES = {
    'customers': 'olist_customers_dataset.csv', 'sellers': 'olist_sellers_dataset.csv',
    'product_category_translation': 'product_category_name_translation.csv',
    'products': 'olist_products_dataset.csv', 'orders': 'olist_orders_dataset.csv',
    'order_items': 'olist_order_items_dataset.csv', 'order_payments': 'olist_order_payments_dataset.csv',
    'order_reviews': 'olist_order_reviews_dataset.csv', 'geolocation': 'olist_geolocation_dataset.csv',
}
KEYS = {'customers': ['customer_id'], 'sellers': ['seller_id'], 'product_category_translation': ['product_category_name'], 'products': ['product_id'], 'orders': ['order_id'], 'order_items': ['order_id', 'order_item_id'], 'order_payments': ['order_id', 'payment_sequential'], 'order_reviews': ['review_id', 'order_id']}
FOREIGN = [('orders','customer_id','customers','customer_id'), ('order_items','order_id','orders','order_id'), ('order_items','product_id','products','product_id'), ('order_items','seller_id','sellers','seller_id'), ('order_payments','order_id','orders','order_id'), ('order_reviews','order_id','orders','order_id')]

def connection_config():
    load_dotenv(ROOT / '.env')
    database = os.getenv('MYSQL_DATABASE', 'ecommerce_db')
    if database != 'ecommerce_db':
        raise ValueError('MYSQL_DATABASE must be ecommerce_db')
    return dict(host=os.getenv('MYSQL_HOST', '127.0.0.1'), port=int(os.getenv('MYSQL_PORT', '3306')), user=os.getenv('MYSQL_USER', 'root'), password=os.getenv('MYSQL_PASSWORD', ''), charset='utf8mb4')
