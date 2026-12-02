"""JSON-serializable tool functions with safe error handling."""
import mysql.connector
import json
from mcp.types import CallToolResult, TextContent
from . import database, business_context
from .config import get_response_limit
from .sql_validator import SQLValidationError

def serialized_result_bytes(payload: dict) -> int:
    """Measure the SDK's duplicated text and structured CallToolResult payload."""
    result = CallToolResult(content=[TextContent(type='text', text=json.dumps(payload, indent=2))], structuredContent=payload, isError=False)
    return len(result.model_dump_json(by_alias=True, exclude_none=True).encode('utf-8'))

def bound_response(payload: dict, limit: int) -> dict:
    if serialized_result_bytes(payload) <= limit:
        return payload
    data = payload.get('data')
    if isinstance(data, dict) and isinstance(data.get('rows'), list):
        rows = data['rows']
        low, high = 0, len(rows)
        while low < high:
            middle = (low + high + 1) // 2
            candidate = {**payload, 'data': {**data, 'rows': rows[:middle], 'row_count': middle, 'truncated': True, 'byte_truncated': True}}
            if serialized_result_bytes(candidate) <= limit:
                low = middle
            else:
                high = middle - 1
        if low:
            return {**payload, 'data': {**data, 'rows': rows[:low], 'row_count': low, 'truncated': True, 'byte_truncated': True}}
    return {'ok': False, 'error': {'code': 'response_too_large', 'message': 'Response exceeds the serialized byte limit; request a smaller result.'}}

def safe_call(action):
    try:
        limit = get_response_limit()
    except ValueError:
        return {'ok': False, 'error': {'code': 'invalid_configuration', 'message': 'Configure MCP_MAX_RESPONSE_BYTES as an integer between 1024 and 65536.'}}
    try:
        return bound_response({'ok': True, 'data': action()}, limit)
    except (SQLValidationError, ValueError) as exc:
        return bound_response({'ok': False, 'error': {'code': 'invalid_request', 'message': str(exc)}}, limit)
    except mysql.connector.Error as exc:
        # Do not leak connection parameters, SQL text, or database-supplied text.
        return {'ok': False, 'error': {'code': 'database_error', 'message': 'Database request failed. Check connectivity, permissions, SQL syntax, or query timeout.', 'mysql_error_code': exc.errno}}
    except OSError:
        return {'ok': False, 'error': {'code': 'resource_error', 'message': 'Required local resource is unavailable.'}}

def list_tables() -> dict:
    return safe_call(lambda: {'tables': database.list_tables()})

def describe_table(table_name: str) -> dict:
    return safe_call(lambda: database.describe_table(table_name))

def get_database_schema() -> dict:
    return safe_call(lambda: {'tables': [database.describe_table(name) for name in database.list_tables()], 'relationships': database.relationships()})

def get_table_relationships() -> dict:
    return safe_call(lambda: {'relationships': database.relationships(), 'note': 'Fixed aggregate views expose no record identifiers or declared foreign keys; do not join aggregates as if they were row-level records.'})

def get_sample_data(table_name: str, limit: int = 5) -> dict:
    return safe_call(lambda: database.sample_data(table_name, limit))

def execute_query(sql: str) -> dict:
    return safe_call(lambda: database.execute_query(sql))

def get_business_context() -> dict:
    return safe_call(lambda: {'content': business_context.get_context()})
