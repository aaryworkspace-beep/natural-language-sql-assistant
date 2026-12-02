# MCP test report

Tested against the local MySQL 9.7.1 instance and `indian_ecommerce_db`, with Python 3.12 and the dedicated `ecommerce_reader` account.

| Check | Actual result |
| --- | --- |
| `python -m pytest -q` | 160 passed in 58.62 seconds; zero failed |
| Privacy-compatible SQL benchmark | 40/40 matched saved columns and rows through the MCP execution layer. See the [per-query report](privacy_sql_benchmark_report.md). |
| Existing SQL benchmark through `execute_query` | All 37 raw-table queries are rejected by the new privacy boundary. An allowed aggregate equivalent matches the saved delivered-order count and total. The old fixture remains unchanged. |
| SQL validation | Safe SELECT, joins, CTEs, windows and unions accepted; tests rejected multiple statements, writes, unauthorized schemas and tables, locks, OUTFILE/DUMPFILE, variables, executable comments, hints, unsafe functions and table-valued functions |
| Table and sample validation | Invalid table names and limits rejected; a query producing more than 1,000 rows returned exactly 1,000 with `truncated: true` |
| Query timeout | A deliberately expensive read-only cross join was interrupted by MySQL error 3024 with the configured 30 ms session timeout |
| Reader permissions | A direct UPDATE affecting zero rows, reads of sensitive customer fields and review text, and a SELECT from Brazilian `ecommerce_db` were denied. `SHOW GRANTS` showed global USAGE and SELECT only on the 16 aggregate views. |
| Connection failure | A failed connection returned a sanitized structured error; the password was absent from the response |
| MCP protocol | Official MCP client initialized the stdio subprocess, discovered exactly seven tools, invoked all seven, and received a structured rejection for a DROP request |
| Byte limit | Configurable 2,048-byte tool-result limit passed local and actual stdio tests; oversized rows were truncated or rejected. |
| Credentials | `.env` mode was 0600; `pip check` found no broken requirements |
| Source row counts after tests | customers 40,000; products 2,000; sales 250,000 |

The aggregate-only boundary blocks the original benchmark SQL; those earlier 37/37 results do not describe the current MCP layer. The unchanged fixture remains usable with the trusted local benchmark script. See [business_metrics.md](business_metrics.md) for definitions and [mcp_architecture.md](mcp_architecture.md) for security limitations.

The Claude Desktop entry was tested with its actual configured interpreter and `PYTHONPATH` from a different working directory. A local MCP client initialized the subprocess, discovered seven tools, and executed an aggregate query returning 250,000 orders. The project owner subsequently confirmed the planned Claude Desktop functional and security checks passed.

The publication rehearsal also passed 160/160 in 58.61 seconds on a separate local MySQL instance with a fresh virtual environment. The 40 aggregate benchmark comparisons are included in the 160. See the [publishing checklist](publishing_checklist.md).
