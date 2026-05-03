import asyncio
from playwright.async_api import async_playwright
import os

async def verify_main_owner():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={'width': 1280, 'height': 800})

        # Navigate to Dashboard
        await page.goto("http://localhost:5000")
        await asyncio.sleep(5)  # Wait for Streamlit to load

        # Capture Dashboard with Hero Card
        await page.screenshot(path="dashboard_hero.png")
        print("Captured dashboard_hero.png")

        # Click on Hero Card (it's an <a> tag now)
        await page.click("a.hero-card")
        await asyncio.sleep(3)

        # Verify we are on Main Owner Guide page
        await page.screenshot(path="main_owner_guide.png")
        print("Captured main_owner_guide.png")

        # Click Finalize Setup
        await page.click("button:has-text('Finalize Setup')")
        await asyncio.sleep(2)
        await page.screenshot(path="setup_finalized.png")
        print("Captured setup_finalized.png")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(verify_main_owner())
