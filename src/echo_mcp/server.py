"""
Echo Park MCP Server - Music Discovery for Local Venues

This is a Model Context Protocol (MCP) server that provides tools for
discovering upcoming concerts at Echo Park venues.
"""

import asyncio
import json
from mcp.server import Server
from mcp.types import Tool, TextContent
import mcp.server.stdio
from .scraper import scrape_echo_shows, scrape_zebulon_shows
from .cache import get_cache_info, clear_cache

server = Server("echo-mcp")

# ============================================================================
# 2. DEFINE WHAT TOOLS ARE AVAILABLE
# ============================================================================
# This decorator tells MCP "here are the tools I can provide"
# Think of this like the menu at a restaurant - it lists what's available
@server.list_tools()
async def list_tools() -> list[Tool]:
    """
    Return a list of tools this server provides.

    Each Tool needs:
    - name: What the LLM will call it by
    - description: Helps the LLM know when to use this tool
    - inputSchema: JSON Schema defining what parameters the tool accepts
    """
    return [
        Tool(
            name="get_upcoming_shows",
            description="Get upcoming concerts at Echo Park venues. Uses cached data if available (cache expires after 30 minutes). Returns artist names, dates, and ticket URLs.",
            inputSchema={
                "type": "object",
                "properties": {
                    "venue_name": {
                        "type": "string",
                        "description": "The venue to check (e.g., 'The Echo', 'Zebulon', or 'all' for all venues)",
                        "enum": ["The Echo", "Zebulon", "all"]
                    },
                    "days_ahead": {
                        "type": "integer",
                        "description": "Number of days ahead to fetch shows for (default: 30)",
                        "default": 30
                    },
                    "force_refresh": {
                        "type": "boolean",
                        "description": "Force refresh by skipping cache (default: false)",
                        "default": False
                    }
                },
                "required": ["venue_name"]
            }
        ),
        Tool(
            name="get_cache_status",
            description="Get information about cached show data for venues (how old the cache is, when it expires).",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        )
    ]


# ============================================================================
# 3. IMPLEMENT THE TOOL LOGIC
# ============================================================================
# This decorator tells MCP "here's what happens when a tool is called"
@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """
    Execute a tool call.

    Args:
        name: The name of the tool being called (e.g., "get_upcoming_shows")
        arguments: Dict of arguments passed by the LLM

    Returns:
        List of TextContent objects - the response the LLM will see
    """

    if name == "get_upcoming_shows":
        # Extract arguments
        venue_name = arguments.get("venue_name", "all")
        days_ahead = arguments.get("days_ahead", 30)
        force_refresh = arguments.get("force_refresh", False)
        use_cache = not force_refresh

        # Fetch shows based on venue
        all_shows = []

        if venue_name in ["The Echo", "all"]:
            echo_shows = await scrape_echo_shows(days_ahead, use_cache=use_cache)
            all_shows.extend(echo_shows)

        if venue_name in ["Zebulon", "all"]:
            zebulon_shows = await scrape_zebulon_shows(days_ahead, use_cache=use_cache)
            all_shows.extend(zebulon_shows)

        # Format the response
        if not all_shows:
            response = f"No upcoming shows found at {venue_name}."
        else:
            cache_note = " (from cache)" if use_cache else " (fresh data)"
            response = f"Found {len(all_shows)} upcoming shows{cache_note}:\n\n"
            for i, show in enumerate(all_shows, 1):
                response += f"{i}. {show['artist']}\n"
                response += f"   Date: {show['date']}\n"
                response += f"   Venue: {show['venue']}\n"
                # Add description if available
                if show.get('description'):
                    response += f"   Info: {show['description']}\n"
                response += f"   Tickets: {show['ticket_url']}\n\n"

        return [TextContent(type="text", text=response)]

    elif name == "get_cache_status":
        # Get cache info for all venues
        venues = ["The Echo", "Zebulon"]
        response = "📦 Cache Status:\n\n"

        for venue in venues:
            info = get_cache_info(venue)
            if info:
                status = "✅ Fresh" if info['is_fresh'] else "⚠️ Stale"
                response += f"{venue}:\n"
                response += f"  {status} - {info['age_minutes']} minutes old\n"
                response += f"  {info['show_count']} shows cached\n"
                response += f"  Expires in {30 - info['age_minutes']} minutes\n\n"
            else:
                response += f"{venue}: ❌ No cache\n\n"

        return [TextContent(type="text", text=response)]

    else:
        raise ValueError(f"Unknown tool: {name}")


# ============================================================================
# 4. MAIN ENTRY POINT - RUN THE SERVER
# ============================================================================
async def main():
    """
    Start the MCP server using stdio transport.

    stdio (standard input/output) means:
    - Claude Desktop will launch this Python script as a subprocess
    - They communicate by writing JSON messages to stdin/stdout
    - This is the simplest transport method for local MCP servers
    """
    from mcp.server.stdio import stdio_server

    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


# When this script is run directly, start the server
if __name__ == "__main__":
    asyncio.run(main())
