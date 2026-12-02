"""Fail-closed MySQL SELECT validation and top-level result cap."""
import re
import sqlglot
from sqlglot import exp
from sqlglot.errors import SqlglotError
from sqlglot.optimizer.scope import Scope, traverse_scope
from .config import DATABASE, MAX_ROWS, TABLES

class SQLValidationError(ValueError):
    pass

# Explicitly allowed scalar, aggregate, analytic and expression nodes. Unknown
# functions, including stored functions and UDFs, are rejected by default.
SAFE_FUNCTIONS = frozenset('AND OR NOT CASE IF COALESCE NULLIF IFNULL COUNT SUM AVG MIN MAX ROUND ABS CEIL CEILING FLOOR MOD POWER SQRT LOWER UPPER LENGTH CHAR_LENGTH CONCAT LEFT SUBSTRING SUBSTRING_INDEX TRIM LTRIM RTRIM REPLACE YEAR MONTH DAY DAYOFMONTH DAYOFWEEK WEEK QUARTER DATE DATEDIFF TIMESTAMPDIFF STR_TO_DATE DATE_ADD DATE_SUB DATE_FORMAT TIME_TO_STR TS_OR_DS_TO_DATE CAST TRY_CAST EXTRACT LAG LEAD ROW_NUMBER RANK DENSE_RANK FIRST_VALUE LAST_VALUE NTH_VALUE NTILE GROUP_CONCAT EXISTS ISNULL GREATEST LEAST'.split())

def validate_table_name(name: str) -> str:
    if not isinstance(name, str) or name not in TABLES:
        raise SQLValidationError('Only the approved aggregate analytics views are accessible; use list_tables')
    return name

def validate_query(sql: str) -> str:
    if not isinstance(sql, str) or not sql.strip() or len(sql) > 50000:
        raise SQLValidationError('SQL must be non-empty text of at most 50,000 characters')
    # Reject all comments, including executable comments and optimizer hints.
    # This deliberately also rejects comment markers inside string literals.
    if any(marker in sql for marker in ('/*', '*/', '--', '#', '\x00')):
        raise SQLValidationError('SQL comments, optimizer hints and NUL bytes are not allowed')
    try:
        statements = sqlglot.parse(sql, read='mysql', error_level=sqlglot.ErrorLevel.RAISE)
        if len(statements) != 1 or statements[0] is None:
            raise SQLValidationError('Exactly one SQL statement is required')
        tree = statements[0]
        if not isinstance(tree, (exp.Select, exp.Union)):
            raise SQLValidationError('Only SELECT queries and SELECT unions are allowed')
        forbidden = (exp.Insert, exp.Update, exp.Delete, exp.Create, exp.Drop, exp.Alter, exp.Command, exp.Into, exp.Lock, exp.Parameter, exp.SessionParameter, exp.PropertyEQ)
        for node in tree.walk():
            if isinstance(node, forbidden):
                raise SQLValidationError('Writes, variables, INTO clauses and locking queries are not allowed')
            if isinstance(node, exp.Dot) and isinstance(node.expression, exp.Func):
                raise SQLValidationError('Schema-qualified functions are not permitted')
            if isinstance(node, exp.Func):
                name = node.name.upper() if isinstance(node, exp.Anonymous) else node.sql_name().upper()
                if name not in SAFE_FUNCTIONS:
                    raise SQLValidationError(f'Function {name} is not permitted')
            if isinstance(node, exp.Table):
                if not isinstance(node.this, exp.Identifier):
                    raise SQLValidationError('Table-valued functions are not permitted')
                if node.catalog or (node.db and node.db != DATABASE):
                    raise SQLValidationError('Only indian_ecommerce_db is accessible')
        scopes = list(traverse_scope(tree))
        if not scopes:
            raise SQLValidationError('Unable to resolve query scope')
        for scope in scopes:
            for _, source in scope.selected_sources.values():
                if isinstance(source, Scope):
                    continue
                if not isinstance(source, exp.Table):
                    raise SQLValidationError('Unsupported query source')
                validate_table_name(source.name)
        limit = tree.args.get('limit')
        if limit is not None:
            n = limit.expression
            if not isinstance(n, exp.Literal) or n.is_string or not re.fullmatch(r'\d+', n.this):
                raise SQLValidationError('LIMIT must be a non-negative integer literal')
            if int(n.this) <= MAX_ROWS:
                return tree.sql(dialect='mysql')
        # One extra row detects truncation without materializing the full result.
        return tree.limit(MAX_ROWS + 1).sql(dialect='mysql')
    except SQLValidationError:
        raise
    except (SqlglotError, ValueError, TypeError, RecursionError) as exc:
        raise SQLValidationError('Invalid or unsupported MySQL query') from exc
