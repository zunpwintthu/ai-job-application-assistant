from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def _save(application: dict) -> str:
    server = Path(__file__).parents[1] / "mcp_server.py"
    params = StdioServerParameters(command=sys.executable, args=[str(server)])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool("save_application", {"application_json": json.dumps(application)})
            if result.isError or not result.content:
                raise RuntimeError("MCP save_application tool failed")
            content = result.content[0]
            saved = getattr(content, "text", None)
            if not saved:
                raise RuntimeError("MCP save_application returned no filename")
            return saved


def save_application_via_mcp(application: dict) -> str:
    return asyncio.run(_save(application))

