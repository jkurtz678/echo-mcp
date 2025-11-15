"""
Test scraper with descriptions
"""

import asyncio
from src.echo_mcp.scraper import scrape_zebulon_shows
from src.echo_mcp.cache import clear_cache


async def main():
    # Clear cache to get fresh data
    clear_cache()

    print("🎵 Scraping Zebulon with descriptions...\n")
    shows = await scrape_zebulon_shows(use_cache=False)

    print(f"Found {len(shows)} shows:\n")

    for i, show in enumerate(shows[:5], 1):
        print(f"{i}. {show['artist']}")
        print(f"   Date: {show['date']}")
        if show.get('description'):
            print(f"   Description: {show['description'][:200]}...")
        else:
            print(f"   Description: (none)")
        print()


if __name__ == "__main__":
    asyncio.run(main())
