# SPDX-License-Identifier: Apache-2.0
"""An MCP server with one tool, and a client that calls it: each tool call is recorded. No model, no key.

    pip install "tallwright-cloud[local,mcp]" "mcp>=2"
    python examples/mcp_tools.py
"""

import asyncio
import sys

import tallwright_cloud as tallwright

SERVE = "--serve"


def serve() -> None:
    from mcp.server import MCPServer

    server = MCPServer("payments", log_level="WARNING")

    @server.tool()
    def refund(order: str, amount: str) -> str:
        """Refund an order."""
        return f"Refunded {amount} for order {order}"

    server.run()


async def main() -> None:
    tallwright.init(key="local")  # first; with an account: tallwright.init(), and TALLWRIGHT_KEY in .env

    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    server = StdioServerParameters(command=sys.executable, args=[__file__, SERVE])
    async with stdio_client(server) as (read, write), ClientSession(read, write) as session:
        await session.initialize()  # from here on, every tool call of this session is recorded
        result = await session.call_tool("refund", {"order": "8812", "amount": "120.00 EUR"})
        print(result.content[0].text)
    tallwright.flush()  # before the program ends: wait for what is still being sent


if __name__ == "__main__":
    if SERVE in sys.argv:
        serve()
    else:
        asyncio.run(main())
