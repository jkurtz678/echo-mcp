"""
Test script for the scraper - run this to see if it works
"""

import asyncio
from src.echo_mcp.scraper import scrape_echo_shows


async def main():
    print("🎵 Scraping The Echo shows page...")
    shows = await scrape_echo_shows()

    print(f"\n✅ Found {len(shows)} shows:\n")

    for i, show in enumerate(shows[:10], 1):  # Show first 10
        print(f"{i}. {show['artist']}")
        print(f"   Date: {show['date']}")
        print(f"   Venue: {show['venue']}")
        print(f"   URL: {show['ticket_url']}")
        print()


if __name__ == "__main__":
    asyncio.run(main())
