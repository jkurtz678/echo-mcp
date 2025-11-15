"""
Entry point for running the MCP server as a module.

This allows you to run: python -m echo_mcp.server
"""

from .server import main
import asyncio

if __name__ == "__main__":
    asyncio.run(main())
