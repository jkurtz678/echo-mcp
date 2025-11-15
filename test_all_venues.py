"""
Test script for all venues
"""

import asyncio
from src.echo_mcp.scraper import scrape_echo_shows, scrape_zebulon_shows


async def main():
    print("🎵 Scraping all venues...\n")

    # Fetch both venues
    echo_shows = await scrape_echo_shows()
    zebulon_shows = await scrape_zebulon_shows()

    all_shows = echo_shows + zebulon_shows

    print(f"✅ Found {len(echo_shows)} shows at The Echo")
    print(f"✅ Found {len(zebulon_shows)} shows at Zebulon")
    print(f"✅ Total: {len(all_shows)} shows\n")

    print("First 10 shows across all venues:")
    for i, show in enumerate(all_shows[:10], 1):
        print(f"{i}. {show['artist']} at {show['venue']}")
        print(f"   Date: {show['date']}")
        print()


if __name__ == "__main__":
    asyncio.run(main())
