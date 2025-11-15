"""
Web scraper for The Echo venue using Playwright.

This module handles scraping upcoming show data from The Echo's website.
"""

from playwright.async_api import async_playwright
from datetime import datetime
from typing import List, Dict, Optional
import re
import json as json_module
from .cache import get_cached_shows, save_cached_shows


async def scrape_echo_shows(days_ahead: int = 30, use_cache: bool = True) -> List[Dict[str, str]]:
    """
    Scrape upcoming shows from The Echo venue website.

    Args:
        days_ahead: Number of days ahead to fetch shows for (not currently used,
                   as we scrape whatever is on the page)
        use_cache: Whether to use cached data if available (default: True)

    Returns:
        List of show dictionaries with keys: artist, date, time, venue, ticket_url
    """
    # Check cache first
    if use_cache:
        cached = get_cached_shows("The Echo")
        if cached is not None:
            return cached

    shows = []

    async with async_playwright() as p:
        # Launch browser in headless mode (no window)
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        try:
            # Navigate to The Echo shows page
            await page.goto('https://www.theecho.com/shows', wait_until='domcontentloaded', timeout=60000)

            # Wait for JavaScript to load content
            await page.wait_for_timeout(5000)

            # Get all text content to inspect
            html = await page.content()

            # Get the full page HTML to search for JSON-LD schema data
            page_html = await page.content()

            # Extract all JSON-LD schema.org event data
            schema_events = {}
            try:
                # Find all script tags with JSON-LD
                schema_pattern = r'<script type="application/ld\+json">(.*?)</script>'
                schema_matches = re.findall(schema_pattern, page_html, re.DOTALL)
                for schema_json in schema_matches:
                    try:
                        schema_data = json_module.loads(schema_json)
                        if isinstance(schema_data, dict) and schema_data.get('@type') == 'MusicEvent':
                            name = schema_data.get('name', '')
                            if name:
                                # Store description by event name for lookup
                                desc = schema_data.get('description', '')
                                if desc:
                                    # Get first paragraph
                                    first_para = desc.split('\n\n')[0][:300]
                                    schema_events[name] = first_para
                    except:
                        pass
            except:
                pass

            # Look for all Ticketmaster links (the show links point to Ticketmaster)
            all_links = await page.query_selector_all('a[href*="ticketmaster.com"]')

            for link in all_links:
                try:
                    href = await link.get_attribute('href')
                    if not href:
                        continue

                    text = await link.text_content()
                    if not text or len(text.strip()) < 3:
                        continue

                    # Skip "Buy Tickets" buttons - we want the artist name links
                    if text.strip().lower() == 'buy tickets':
                        continue

                    # Try to find date info from the URL or nearby elements
                    date_text = ""
                    # Ticketmaster URLs often have dates like: .../11-15-2025/event/...
                    date_match = re.search(r'(\d{1,2})-(\d{1,2})-(\d{4})', href)
                    if date_match:
                        month, day, year = date_match.groups()
                        # Convert to readable format
                        from datetime import datetime
                        try:
                            date_obj = datetime(int(year), int(month), int(day))
                            date_text = date_obj.strftime('%b %d')
                        except:
                            date_text = f"{month}/{day}"

                    # Try to get description from schema data
                    artist_name = text.strip()
                    description = schema_events.get(artist_name, "")

                    shows.append({
                        'artist': artist_name,
                        'date': date_text if date_text else "TBA",
                        'time': "TBA",
                        'venue': 'The Echo',
                        'ticket_url': href,
                        'description': description
                    })

                except Exception as e:
                    continue

        finally:
            await browser.close()

    # Remove duplicates
    seen_urls = set()
    unique_shows = []
    for show in shows:
        if show['ticket_url'] not in seen_urls:
            seen_urls.add(show['ticket_url'])
            unique_shows.append(show)

    # Save to cache
    if use_cache:
        save_cached_shows("The Echo", unique_shows)

    return unique_shows


async def scrape_zebulon_shows(days_ahead: int = 30, use_cache: bool = True) -> List[Dict[str, str]]:
    """
    Scrape upcoming shows from Zebulon venue website.

    Args:
        days_ahead: Number of days ahead to fetch shows for
        use_cache: Whether to use cached data if available (default: True)

    Returns:
        List of show dictionaries with keys: artist, date, time, venue, ticket_url
    """
    # Check cache first
    if use_cache:
        cached = get_cached_shows("Zebulon")
        if cached is not None:
            return cached

    shows = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        try:
            # Navigate to Zebulon events page
            await page.goto('https://zebulon.la/', wait_until='domcontentloaded', timeout=60000)

            # Wait for JavaScript to load content
            await page.wait_for_timeout(5000)

            # Look for all event articles (each show is in an article element)
            articles = await page.query_selector_all('article')

            for article in articles:
                try:
                    # Find the time element (contains date and time)
                    time_elem = await article.query_selector('time')
                    date_time_text = ""
                    if time_elem:
                        date_time_text = await time_elem.text_content()

                    # Find the artist name link (has class dice_event-title)
                    artist_link = await article.query_selector('a[class*="dice_event-title"]')
                    if not artist_link:
                        continue

                    artist_name = await artist_link.text_content()
                    if not artist_name or len(artist_name.strip()) < 3:
                        continue

                    # Find the ticket URL (the Buy now or Join Waiting List link)
                    ticket_link = await article.query_selector('a[href*="dice.fm"]')
                    ticket_url = ""
                    if ticket_link:
                        ticket_url = await ticket_link.get_attribute('href')

                    if not ticket_url:
                        continue

                    # Parse date/time from text like "Sat 15 Nov ― 7:00pm"
                    date_text = "TBA"
                    time_text = "TBA"
                    if date_time_text:
                        parts = date_time_text.split('―')
                        if len(parts) == 2:
                            date_text = parts[0].strip()  # "Sat 15 Nov"
                            time_text = parts[1].strip()  # "7:00pm"
                        else:
                            date_text = date_time_text.strip()

                    # Try to extract description from JSON-LD schema in the article
                    description = ""
                    full_text = await article.text_content()
                    if '"description"' in full_text:
                        # Extract the JSON-LD data
                        try:
                            # Find JSON-LD blob in the text - it starts with [{"@context" and ends with }]
                            json_start = full_text.find('[{"@context"')
                            if json_start != -1:
                                # Need to find the matching closing bracket
                                # Count brackets to find the end
                                bracket_count = 0
                                json_end = json_start
                                in_string = False
                                escape_next = False

                                for i in range(json_start, len(full_text)):
                                    char = full_text[i]

                                    if escape_next:
                                        escape_next = False
                                        continue

                                    if char == '\\':
                                        escape_next = True
                                        continue

                                    if char == '"' and not escape_next:
                                        in_string = not in_string

                                    if not in_string:
                                        if char == '[' or char == '{':
                                            bracket_count += 1
                                        elif char == ']' or char == '}':
                                            bracket_count -= 1
                                            if bracket_count == 0:
                                                json_end = i + 1
                                                break

                                if json_end > json_start:
                                    json_text = full_text[json_start:json_end]
                                    schema_data = json_module.loads(json_text)
                                    if schema_data and len(schema_data) > 0:
                                        event_data = schema_data[0]
                                        description = event_data.get('description', '')
                                        # Extract actual description (skip first line which is usually just the title)
                                        if description:
                                            # Remove markdown formatting
                                            description = description.replace('**', '')
                                            # Split by double newline to get paragraphs
                                            paragraphs = description.split('\n\n')
                                            # Skip first paragraph if it's just the title
                                            if len(paragraphs) > 1 and paragraphs[0].strip() == artist_name.strip():
                                                description = paragraphs[1][:300]
                                            else:
                                                description = paragraphs[0][:300]
                        except Exception as e:
                            pass

                    shows.append({
                        'artist': artist_name.strip(),
                        'date': date_text,
                        'time': time_text,
                        'venue': 'Zebulon',
                        'ticket_url': ticket_url,
                        'description': description.strip() if description else ""
                    })

                except Exception as e:
                    continue

        finally:
            await browser.close()

    # Remove duplicates
    seen_urls = set()
    unique_shows = []
    for show in shows:
        if show['ticket_url'] not in seen_urls:
            seen_urls.add(show['ticket_url'])
            unique_shows.append(show)

    # Save to cache
    if use_cache:
        save_cached_shows("Zebulon", unique_shows)

    return unique_shows
