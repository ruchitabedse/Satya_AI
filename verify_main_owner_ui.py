import asyncio
from playwright.async_api import async_playwright
import os

async def verify():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context(viewport={'width': 1280, 'height': 1000})
        page = await context.new_page()

        print("Navigating to Dashboard...")
        await page.goto("http://localhost:5000", wait_until="networkidle")
        await page.wait_for_timeout(5000)  # Wait for Streamlit to fully render
        await page.screenshot(path="dashboard_verification.png")
        print("Dashboard screenshot saved.")

        print("Navigating to Main Owner page...")
        # Target the sidebar radio for "Main Owner"
        await page.get_by_test_id("stSidebar").get_by_text("Main Owner", exact=True).click()
        await page.wait_for_timeout(3000)
        await page.screenshot(path="main_owner_verification.png")
        print("Main Owner page screenshot saved.")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(verify())
