import asyncio
from playwright.async_api import async_playwright
import os
import time

async def verify():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={'width': 1280, 'height': 1200})

        # 1. Dashboard View (Hero & Compact Cards)
        try:
            await page.goto("http://localhost:5000", wait_until="networkidle")
            # Wait for streamlit to render
            await page.wait_for_timeout(5000)
            await page.screenshot(path="dashboard_v2.png", full_page=True)
            print("Captured dashboard_v2.png")
        except Exception as e:
            print(f"Error capturing dashboard: {e}")

        # 2. Main Owner Page View
        try:
            await page.goto("http://localhost:5000/?page=Main+Owner", wait_until="networkidle")
            await page.wait_for_timeout(5000)
            await page.screenshot(path="main_owner_page_v2.png", full_page=True)
            print("Captured main_owner_page_v2.png")
        except Exception as e:
            print(f"Error capturing main owner page: {e}")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(verify())
