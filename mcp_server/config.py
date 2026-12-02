"""Load dedicated server configuration without exposing credentials."""
from dataclasses import dataclass, field
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
DATABASE = 'indian_ecommerce_db'
TABLES = frozenset({'analytics_sales_monthly', 'analytics_sales_by_state', 'analytics_sales_by_category',
                    'analytics_sales_by_payment', 'analytics_sales_by_coupon', 'analytics_sales_by_rating',
                    'analytics_customer_tiers', 'analytics_inventory',
                    'analytics_sales_by_state_category', 'analytics_sales_by_city_category',
                    'analytics_sales_by_state_month', 'analytics_sales_by_category_month',
                    'analytics_sales_by_state_payment', 'analytics_sales_by_category_payment',
                    'analytics_sales_by_product', 'analytics_sales_by_brand'})
MAX_ROWS = 1000
MAX_RESPONSE_BYTES = 65536

def get_response_limit() -> int:
    """Limit serialized MCP tool results, including text and structured copies."""
    load_dotenv(ROOT / '.env', override=False)
    try:
        value = int(os.getenv('MCP_MAX_RESPONSE_BYTES', str(MAX_RESPONSE_BYTES)))
    except ValueError as exc:
        raise ValueError('MCP_MAX_RESPONSE_BYTES must be an integer') from exc
    if not 1024 <= value <= MAX_RESPONSE_BYTES:
        raise ValueError('MCP_MAX_RESPONSE_BYTES must be between 1024 and 65536')
    return value

@dataclass(frozen=True)
class Settings:
    host: str
    port: int
    user: str
    password: str = field(repr=False)
    timeout_ms: int = 10000

def get_settings() -> Settings:
    load_dotenv(ROOT / '.env', override=False)
    user, password = os.getenv('MCP_DB_USER'), os.getenv('MCP_DB_PASSWORD')
    if user != 'ecommerce_reader' or not password or password == 'replace-with-generated-reader-password':
        raise ValueError('Configure the dedicated ecommerce_reader account and its password in .env')
    try:
        port = int(os.getenv('MCP_DB_PORT', '3306'))
        timeout = int(os.getenv('MCP_QUERY_TIMEOUT_MS', '10000'))
    except ValueError as exc:
        raise ValueError('Port and query timeout must be integers') from exc
    if not 1 <= port <= 65535 or not 1 <= timeout <= 60000:
        raise ValueError('Port must be 1–65535 and query timeout must be 1–60000 ms')
    return Settings(os.getenv('MCP_DB_HOST', '127.0.0.1'), port, user, password, timeout)
