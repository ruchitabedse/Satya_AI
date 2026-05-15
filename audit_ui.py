import asyncio
from playwright.async_api import async_playwright
import os

async def audit():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        try:
            await page.goto("http://localhost:5000")
            await page.wait_for_timeout(5000)
            os.makedirs("verification", exist_ok=True)
            await page.screenshot(path="verification/dashboard_initial.png")

            # Click on Main Owner link in sidebar radio - use first() to avoid strict mode error if multiple found
            # Or use nth(0)
            await page.locator('[data-testid="stSidebar"] p').get_by_text("Main Owner").first.click()
            await page.wait_for_timeout(3000)
            await page.screenshot(path="verification/main_owner_page.png")

            print("Screenshots taken.")
        except Exception as e:
            print(f"Error: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(audit())
