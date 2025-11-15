"""
Debug script to see what the page structure looks like
"""

import asyncio
from playwright.async_api import async_playwright


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # Show browser
        page = await browser.new_page()

        await page.goto('https://www.theecho.com/shows', wait_until='networkidle')

        # Take a screenshot
        await page.screenshot(path='echo_page.png')
        print("Screenshot saved to echo_page.png")

        # Get the HTML and save it
        html = await page.content()
        with open('echo_page.html', 'w') as f:
            f.write(html)
        print("HTML saved to echo_page.html")

        # Try to find show cards with different selectors
        print("\nLooking for show elements...")

        # Try finding by common patterns
        selectors_to_try = [
            'article',
            '[class*="card"]',
            '[class*="event"]',
            '[class*="show"]',
            'a[href*="ticketmaster"]',
            'a[href*="ticket"]',
        ]

        for selector in selectors_to_try:
            elements = await page.query_selector_all(selector)
            if elements:
                print(f"  Found {len(elements)} elements matching: {selector}")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
