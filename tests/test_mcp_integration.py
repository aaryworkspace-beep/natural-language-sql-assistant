"""Real MCP client: subprocess initialization, discovery and all tool calls."""
import asyncio
import json
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp_server.config import ROOT

def test_real_mcp_stdio_protocol():
    async def run():
        params = StdioServerParameters(command=sys.executable, args=['-m', 'mcp_server.server'], cwd=ROOT)
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                initialized = await session.initialize()
                assert initialized.serverInfo.name == 'Indian E-Commerce SQL Assistant'
                listed = await session.list_tools()
                names = {item.name for item in listed.tools}
                assert names == {'list_tables', 'describe_table', 'get_database_schema', 'get_table_relationships', 'get_sample_data', 'execute_query', 'get_business_context'}
                calls = [
                    ('list_tables', {}), ('describe_table', {'table_name':'analytics_sales_monthly'}),
                    ('get_database_schema', {}), ('get_table_relationships', {}),
                    ('get_sample_data', {'table_name':'analytics_inventory', 'limit':2}),
                    ('execute_query', {'sql':'SELECT SUM(order_count) AS n FROM analytics_sales_monthly'}),
                    ('get_business_context', {}),
                ]
                for name, args in calls:
                    result = await session.call_tool(name, args)
                    assert not result.isError, (name, result)
                    data = result.structuredContent or json.loads(result.content[0].text)
                    assert data['ok'], (name, data)
                result = await session.call_tool('execute_query', {'sql':'DROP TABLE sales'})
                data = result.structuredContent or json.loads(result.content[0].text)
                assert data['error']['code'] == 'invalid_request'
    asyncio.run(run())

def test_stdio_response_size_cap():
    async def run():
        params = StdioServerParameters(command=sys.executable, args=['-m', 'mcp_server.server'], cwd=ROOT,
                                       env={'MCP_MAX_RESPONSE_BYTES': '2048'})
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.call_tool('execute_query', {'sql':'SELECT a.order_month, b.order_status FROM analytics_sales_monthly a CROSS JOIN analytics_sales_monthly b'})
                assert not result.isError
                payload = result.structuredContent or json.loads(result.content[0].text)
                assert payload['data']['byte_truncated'] is True
                assert len(result.model_dump_json(by_alias=True, exclude_none=True).encode('utf-8')) <= 2048
    asyncio.run(run())
