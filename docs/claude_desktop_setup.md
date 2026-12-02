# Claude Desktop setup

The existing macOS configuration at `~/Library/Application Support/Claude/claude_desktop_config.json` was backed up before registering `indian-ecommerce-sql`. Existing values were preserved. The backup was written beside the configuration with a timestamp; it contains the original configuration and should be kept private.

Install Claude Desktop on macOS and sign in. Follow the [fresh-install steps](../README.md#local-setup-on-macos) to register the server.

The registration uses the project's absolute `.venv/bin/python`, arguments `-m mcp_server.server`, and project `PYTHONPATH`. It contains no database credentials. The server loads the ignored project `.env` by an absolute path derived from its source file, regardless of the working directory. Keep that file private and do not paste its contents into prompts, screenshots, or logs. MySQL must be running and `ecommerce_reader` must retain SELECT on the fixed analytics views.

`MCP_MAX_RESPONSE_BYTES` in `.env` or the environment defaults to 65,536 and accepts 1,024–65,536 bytes. It limits the serialized MCP tool-result object, including text and structured payloads, but not the surrounding JSON-RPC envelope or intermediate query memory. A smaller value can truncate or reject a result. `MCP_QUERY_TIMEOUT_MS` controls the SELECT timeout.

## Start and check

1. Start local MySQL. Install Claude Desktop if necessary. If it is already open, quit it fully and reopen it to reload local MCP settings.
2. In Claude Desktop, select the `+` beside the chat box and then **Connectors**; look for `indian-ecommerce-sql`. Depending on the app version, use Settings → Desktop app → Extensions → Manage, or Settings → Developer → This computer, to inspect local server status and logs.
3. Confirm the seven tools: `list_tables`, `describe_table`, `get_database_schema`, `get_table_relationships`, `get_sample_data`, `execute_query`, and `get_business_context`.
4. Ask: “Using `indian-ecommerce-sql`, list the available analytics views, read the business context, and calculate delivered order count and delivered net sales by year. Treat currency as unspecified.” Review tool calls and any suppression warnings. Another test: “Using the payment analytics view, compare delivered order counts by payment method.”

The server exposes fixed, preaggregated views, not original tables or customer-level records. It cannot answer individual customer, order, or review questions. Groups with fewer than 30 source rows are suppressed and totals may be incomplete. Suppression is not formal anonymization; aggregate inference remains possible. SQL and returned text are untrusted data. See [MCP architecture](mcp_architecture.md) for limitations.

To verify the configured executable and `.env` loading without launching Claude Desktop, run `./.venv/bin/python scripts/check_claude_stdio.py` from the project root. Run `./.venv/bin/python -m pytest -q` for the tests. A successful local protocol check does not prove Claude Desktop has connected; verify an in-app invocation after installation or restart.
