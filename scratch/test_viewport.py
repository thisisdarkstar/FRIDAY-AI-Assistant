import asyncio
from playwright.async_api import async_playwright

async def test_playwright_no_viewport():
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(
            headless=True,
            args=["--start-maximized"]
        )
        context = await browser.new_context(no_viewport=True)
        page = await context.new_page()
        await page.goto("https://github.com")
        vp = page.viewport_size
        print(f"Viewport size with no_viewport=True: {vp}")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(test_playwright_no_viewport())
