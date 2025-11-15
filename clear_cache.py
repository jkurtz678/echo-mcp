"""
Clear the cache to force re-scraping with new description fields
"""

from src.echo_mcp.cache import clear_cache

clear_cache()
print("✅ Cache cleared! Next scrape will get fresh data with descriptions.")
