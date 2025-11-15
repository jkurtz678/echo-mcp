"""
Debug script to inspect Zebulon's page structure
"""

import asyncio
from playwright.async_api import async_playwright


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        await page.goto('https://zebulon.la/', wait_until='domcontentloaded', timeout=60000)
        await page.wait_for_timeout(5000)

        # Get all links
        links = await page.query_selector_all('a')
        print(f"Total links found: {len(links)}\n")

        print("First 50 hrefs with text:")
        for i, link in enumerate(links[:50]):
            href = await link.get_attribute('href')
            text = await link.text_content()
            if text:
                text = text.strip()[:60]
            print(f"{i+1}. {href} - {text}")

        # Look for event-specific patterns
        print("\n\n=== Looking for event elements ===")
        selectors = [
            '[class*="event"]',
            '[class*="show"]',
            '[class*="dice"]',
            'article',
        ]

        for selector in selectors:
            elements = await page.query_selector_all(selector)
            if elements:
                print(f"Found {len(elements)} elements with selector: {selector}")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
