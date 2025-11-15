"""
Test script for Zebulon scraper
"""

import asyncio
from src.echo_mcp.scraper import scrape_zebulon_shows


async def main():
    print("🎵 Scraping Zebulon shows page...")
    shows = await scrape_zebulon_shows()

    print(f"\n✅ Found {len(shows)} shows:\n")

    for i, show in enumerate(shows[:15], 1):  # Show first 15
        print(f"{i}. {show['artist']}")
        print(f"   Date: {show['date']}")
        print(f"   Venue: {show['venue']}")
        print(f"   URL: {show['ticket_url']}")
        print()


if __name__ == "__main__":
    asyncio.run(main())
