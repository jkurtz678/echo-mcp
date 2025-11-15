"""
Simple file-based cache for show data.

This prevents re-scraping the same venue multiple times within a short period.
"""

import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from pathlib import Path


# Cache directory - store cache files in a .cache folder
CACHE_DIR = Path.home() / ".cache" / "echo-mcp"
CACHE_DURATION_MINUTES = 30  # Cache expires after 30 minutes


def _get_cache_path(venue_name: str) -> Path:
    """Get the cache file path for a venue."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = venue_name.lower().replace(" ", "_")
    return CACHE_DIR / f"{safe_name}.json"


def get_cached_shows(venue_name: str) -> Optional[List[Dict[str, str]]]:
    """
    Get cached shows for a venue if cache exists and is fresh.

    Args:
        venue_name: Name of the venue (e.g., "The Echo")

    Returns:
        List of shows if cache is valid, None if cache is stale or doesn't exist
    """
    cache_path = _get_cache_path(venue_name)

    if not cache_path.exists():
        return None

    try:
        with open(cache_path, 'r') as f:
            cache_data = json.load(f)

        # Check if cache is still fresh
        cached_time = datetime.fromisoformat(cache_data['timestamp'])
        now = datetime.now()
        age = now - cached_time

        if age > timedelta(minutes=CACHE_DURATION_MINUTES):
            # Cache is stale
            return None

        return cache_data['shows']

    except (json.JSONDecodeError, KeyError, ValueError):
        # Cache file is corrupt, ignore it
        return None


def save_cached_shows(venue_name: str, shows: List[Dict[str, str]]) -> None:
    """
    Save shows to cache.

    Args:
        venue_name: Name of the venue
        shows: List of show dictionaries to cache
    """
    cache_path = _get_cache_path(venue_name)

    cache_data = {
        'timestamp': datetime.now().isoformat(),
        'venue': venue_name,
        'shows': shows
    }

    with open(cache_path, 'w') as f:
        json.dump(cache_data, f, indent=2)


def clear_cache(venue_name: Optional[str] = None) -> None:
    """
    Clear cache for a specific venue or all venues.

    Args:
        venue_name: Name of venue to clear, or None to clear all caches
    """
    if venue_name:
        cache_path = _get_cache_path(venue_name)
        if cache_path.exists():
            cache_path.unlink()
    else:
        # Clear all cache files
        if CACHE_DIR.exists():
            for cache_file in CACHE_DIR.glob("*.json"):
                cache_file.unlink()


def get_cache_info(venue_name: str) -> Optional[Dict[str, str]]:
    """
    Get information about the cache for a venue.

    Args:
        venue_name: Name of the venue

    Returns:
        Dict with cache info (age, show count) or None if no cache exists
    """
    cache_path = _get_cache_path(venue_name)

    if not cache_path.exists():
        return None

    try:
        with open(cache_path, 'r') as f:
            cache_data = json.load(f)

        cached_time = datetime.fromisoformat(cache_data['timestamp'])
        now = datetime.now()
        age = now - cached_time

        minutes_old = int(age.total_seconds() / 60)
        is_fresh = age <= timedelta(minutes=CACHE_DURATION_MINUTES)

        return {
            'age_minutes': minutes_old,
            'is_fresh': is_fresh,
            'show_count': len(cache_data.get('shows', [])),
            'cached_at': cache_data['timestamp']
        }

    except (json.JSONDecodeError, KeyError, ValueError):
        return None
