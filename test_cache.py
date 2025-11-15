"""
Test caching system
"""

import asyncio
import time
from src.echo_mcp.scraper import scrape_echo_shows, scrape_zebulon_shows
from src.echo_mcp.cache import get_cache_info, clear_cache


async def main():
    print("🧪 Testing cache system\n")

    # Clear cache to start fresh
    clear_cache()
    print("✅ Cleared all caches\n")

    # First fetch - should scrape (slow)
    print("📡 First fetch (no cache)...")
    start = time.time()
    echo_shows = await scrape_echo_shows()
    duration = time.time() - start
    print(f"   Took {duration:.2f} seconds")
    print(f"   Found {len(echo_shows)} shows at The Echo\n")

    # Check cache info
    cache_info = get_cache_info("The Echo")
    if cache_info:
        print(f"📦 Cache created: {cache_info['show_count']} shows cached")
        print(f"   Age: {cache_info['age_minutes']} minutes old")
        print(f"   Fresh: {cache_info['is_fresh']}\n")

    # Second fetch - should use cache (fast!)
    print("⚡ Second fetch (using cache)...")
    start = time.time()
    echo_shows_cached = await scrape_echo_shows()
    duration = time.time() - start
    print(f"   Took {duration:.2f} seconds (should be instant!)")
    print(f"   Found {len(echo_shows_cached)} shows\n")

    # Test with both venues
    print("🎵 Fetching both venues with cache...")
    start = time.time()
    zebulon_shows = await scrape_zebulon_shows()  # First time, will scrape
    echo_again = await scrape_echo_shows()  # Uses cache
    duration = time.time() - start
    print(f"   Took {duration:.2f} seconds total")
    print(f"   The Echo: {len(echo_again)} shows (from cache)")
    print(f"   Zebulon: {len(zebulon_shows)} shows (scraped)\n")

    # Now both should be cached
    print("⚡ Fetching both venues again (both cached)...")
    start = time.time()
    echo_final = await scrape_echo_shows()
    zebulon_final = await scrape_zebulon_shows()
    duration = time.time() - start
    print(f"   Took {duration:.2f} seconds (should be instant!)")
    print(f"   Total shows: {len(echo_final) + len(zebulon_final)}")


if __name__ == "__main__":
    asyncio.run(main())
