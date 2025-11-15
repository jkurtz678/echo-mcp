"""
Debug script to find where dates are stored on Zebulon's page
"""

import asyncio
from playwright.async_api import async_playwright


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        await page.goto('https://zebulon.la/', wait_until='domcontentloaded', timeout=60000)
        await page.wait_for_timeout(5000)

        # Find the first few event articles and inspect their structure
        articles = await page.query_selector_all('article')

        print(f"Found {len(articles)} article elements\n")

        for i, article in enumerate(articles[:3]):
            print(f"=== Article {i+1} ===")

            # Get all text content
            text = await article.text_content()
            print(f"Full text: {text[:200]}")

            # Look for date-related elements
            all_elements = await article.query_selector_all('*')
            print(f"\nLooking at {len(all_elements)} child elements for dates...")

            for elem in all_elements[:20]:
                elem_text = await elem.text_content()
                if elem_text and len(elem_text.strip()) < 50:  # Short text likely to be dates
                    tag = await elem.evaluate('el => el.tagName')
                    classes = await elem.get_attribute('class')
                    print(f"  {tag} (class={classes}): {elem_text.strip()}")

            print("\n")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
