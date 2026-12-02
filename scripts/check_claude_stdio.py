"""Probe the configured Claude Desktop stdio command without displaying secrets."""
import asyncio
import json
from pathlib import Path
import tempfile
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

CONFIG = Path.home() / 'Library/Application Support/Claude/claude_desktop_config.json'
EXPECTED = {'list_tables', 'describe_table', 'get_database_schema', 'get_table_relationships', 'get_sample_data', 'execute_query', 'get_business_context'}

async def check():
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    entry = config['mcpServers']['indian-ecommerce-sql']
    params = StdioServerParameters(command=entry['command'], args=entry['args'], env=entry['env'], cwd=tempfile.gettempdir())
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            initialized = await session.initialize()
            names = {item.name for item in (await session.list_tools()).tools}
            if names != EXPECTED: raise RuntimeError('MCP tool discovery did not match the expected seven tools')
            result = await session.call_tool('execute_query', {'sql': 'SELECT SUM(order_count) AS order_count FROM analytics_sales_monthly'})
            if result.isError: raise RuntimeError('Aggregate MCP query failed')
            data = result.structuredContent or json.loads(result.content[0].text)
            if not data.get('ok') or data['data']['rows'] != [['250000']]:
                raise RuntimeError('Aggregate MCP query returned an unexpected result')
            print(f'Stdio initialized: {initialized.serverInfo.name}; discovered {len(names)} tools; aggregate order count 250000.')

if __name__ == '__main__': asyncio.run(check())
