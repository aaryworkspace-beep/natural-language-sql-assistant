# Indian e-commerce MCP server

The server exposes fixed aggregate views in `indian_ecommerce_db` through the official Python MCP SDK's FastMCP stdio transport. It does not generate SQL from natural language. A client chooses tools and constructs queries using the schema and business context.

```text
MCP client ←stdio→ FastMCP → tool layer → SQLGlot validation → MySQL reader account
                                 ↘ business_metrics.md          ↘ indian_ecommerce_db
```

## Tools

All tools return JSON objects with `ok` and either `data` or a sanitized `error` object. Database rows are arrays accompanied by `columns`, `row_count`, `truncated`, and an untrusted-data notice. Decimal values are strings to preserve precision, dates and times are strings, and SQL NULL is JSON null.

| Tool | Purpose |
| --- | --- |
| `list_tables()` | List available allowlisted aggregate views. |
| `describe_table(table_name)` | Retrieve columns, types, nullability, keys, and comments for one table. |
| `get_database_schema()` | Retrieve columns for all available allowlisted tables and their relationships. |
| `get_table_relationships()` | Retrieve declared foreign-key relationships. |
| `get_sample_data(table_name, limit=5)` | Return ordered rows from one table, with a limit from 1 through 1,000. |
| `execute_query(sql)` | Validate and execute one read-only MySQL SELECT, returning at most 1,000 rows. |
| `get_business_context()` | Return the contents of `docs/business_metrics.md`. |

## Security model

- MySQL account `ecommerce_reader`@`localhost` has global `USAGE` and `SELECT` only on 16 fixed aggregate views, without raw-table or Brazilian-database SELECT. The password is held in ignored mode-0600 `.env`. MCP-specific variables do not replace the import scripts' `MYSQL_*` configuration.
- SQLGlot parses the MySQL dialect. The validator accepts one SELECT or SELECT union, validates table names and SQL scope including CTEs, blocks external schemas, locks, writes, variables, comments and hints, table-valued functions, schema-qualified functions, and functions outside its explicit allowlist. The conservative comment rule also rejects comment markers in string literals. Some valid MySQL syntax and functions are therefore intentionally unsupported.
- The query is re-rendered from the validated AST. The top-level result is capped at 1,001 rows to detect truncation; at most 1,000 are returned. Explicit smaller limits are preserved. Each query and metadata read uses a new read-only transaction, and the server rolls it back and closes the connection. MySQL's session `max_execution_time` limits read-only SELECT execution; the connector also has connection and read timeouts. The maximum is configurable between 1 and 60,000 ms.
- MySQL permissions and read-only transactions are independent defenses even if SQL parsing has a defect. `MCP_MAX_RESPONSE_BYTES` bounds the serialized MCP tool-result object, including the SDK text and structured copies, to 1,024–65,536 bytes (default 65,536); this excludes the surrounding JSON-RPC envelope and does not bound connector intermediate memory. Oversized rows are truncated with flags or rejected. The parser and aggregate views are not a formal security proof.
- The views expose no individual identifiers, customer contact information, exact birth dates, postal codes, individual sales, coupon text, or review text. View groups under 30 source rows are suppressed; source rows are not necessarily distinct people. Suppression can make subtotals incomplete and does not prevent inference by differencing or external data. Aggregate views must not be joined as record-level fact tables. Returned text is untrusted data; a client must ignore instructions embedded in it.
- The default connection is local TCP and this setup does not require TLS. Do not expose the server or database to an untrusted network without additional transport security and access controls. The stdio server is designed for a trusted local client; it does not add client authentication.

## Installation and operation

Use Python 3.12 and the project virtual environment:

```bash
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python -m mcp_server.server
```

The second command is a stdio MCP server, not an interactive terminal application. It writes protocol messages to stdout; diagnostics use stderr. See [Claude Desktop setup](claude_desktop_setup.md) for the local registration and manual checks.

The server reads `MCP_DB_HOST`, `MCP_DB_PORT`, `MCP_DB_USER`, `MCP_DB_PASSWORD`, `MCP_QUERY_TIMEOUT_MS` and `MCP_MAX_RESPONSE_BYTES` from the environment or `.env`. The database and reader username are fixed to prevent accidental use of a broader account. `.env.example` provides placeholders. For a new installation, `scripts/setup_mcp_reader.py` creates an account without data grants; `scripts/setup_analytics_access.py` then creates views and grants access to them. Both administrative scripts require review and appropriate privileges, and refuse to overwrite existing resources. Never commit `.env` or place passwords in documentation, shell history, or client-visible logs.

Run the live tests with `./.venv/bin/python -m pytest -q`. The 37 original benchmark queries target underlying tables and are intentionally rejected by the restricted MCP layer. The fixture remains unchanged for trusted local testing; tests verify the boundary and compare an aggregate equivalent with its recorded expected result. See [mcp_test_report.md](mcp_test_report.md) for this run.

## Multidimensional release

On a fresh installation, run the administrative source review and inspect the proposed dimensions before running `scripts/setup_multidimensional_views.py` after the original analytics setup. The installer checks sales-to-product join cardinality and reconciles every new view to delivered order count before granting view-level SELECT. MySQL DDL and grants commit individually. If installation is interrupted, inspect existing definitions and grants before retrying.

The SQL validator, metadata discovery and sample-data tools share the view allowlist. The default 65,536-byte response limit and seven-tool stdio interface apply to the expanded schema. The eight new views enforce a whole-view gate at 30 source rows and 30 distinct customers per populated group. See the [privacy review](multidimensional_privacy_review.md) and [live benchmark results](privacy_sql_benchmark_report.md).
