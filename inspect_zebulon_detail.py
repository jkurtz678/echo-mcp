"""
Debug script to see what additional info is available for each show
"""

import asyncio
from playwright.async_api import async_playwright


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        await page.goto('https://zebulon.la/', wait_until='domcontentloaded', timeout=60000)
        await page.wait_for_timeout(5000)

        # Find first few articles
        articles = await page.query_selector_all('article')

        print(f"Found {len(articles)} shows\n")

        for i, article in enumerate(articles[:3]):
            print(f"{'='*60}")
            print(f"Show {i+1}")
            print(f"{'='*60}")

            # Get all text
            full_text = await article.text_content()
            print(f"Full text:\n{full_text}\n")

            # Look for image
            img = await article.query_selector('img')
            if img:
                img_src = await img.get_attribute('src')
                img_alt = await img.get_attribute('alt')
                print(f"Image: {img_src}")
                print(f"Alt text: {img_alt}\n")

            # Look for description or genre tags
            all_divs = await article.query_selector_all('div, p, span')
            print(f"Looking through {len(all_divs)} elements for descriptions...\n")

            for elem in all_divs[:15]:
                text = await elem.text_content()
                if text and 10 < len(text.strip()) < 200:
                    tag = await elem.evaluate('el => el.tagName')
                    classes = await elem.get_attribute('class')
                    print(f"  {tag} (class={classes}): {text.strip()[:100]}")

            print("\n")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
