"""
Dump the actual HTML after JavaScript loads
"""

import asyncio
from playwright.async_api import async_playwright


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        await page.goto('https://www.theecho.com/shows', wait_until='domcontentloaded', timeout=60000)
        await page.wait_for_timeout(5000)

        # Get all links
        links = await page.query_selector_all('a')
        print(f"Total links found: {len(links)}\n")

        print("First 30 hrefs:")
        for i, link in enumerate(links[:30]):
            href = await link.get_attribute('href')
            text = await link.text_content()
            if text:
                text = text.strip()[:50]
            print(f"{i+1}. {href} - {text}")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
