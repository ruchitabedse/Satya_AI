import asyncio
from playwright.async_api import async_playwright
import os
import subprocess
import time

async def verify_ui():
    # Start streamlit in the background
    proc = subprocess.Popen(["uv", "run", "streamlit", "run", "app.py", "--server.port", "8501", "--server.headless", "true"])
    time.sleep(10) # Wait for it to start

    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch()

            # Desktop view
            page = await browser.new_page(viewport={'width': 1280, 'height': 800})
            await page.goto("http://localhost:8501")
            await page.wait_for_timeout(5000)
            await page.screenshot(path="verification/screenshots/dashboard_desktop.png")

            # Navigate to Main Owner Guide
            await page.click("text=Main Owner Guide")
            await page.wait_for_timeout(3000)
            await page.screenshot(path="verification/screenshots/main_owner_guide_desktop.png")

            # Mobile view
            mobile_page = await browser.new_page(viewport={'width': 375, 'height': 667}, is_mobile=True)
            await mobile_page.goto("http://localhost:8501")
            await mobile_page.wait_for_timeout(5000)
            await mobile_page.screenshot(path="verification/screenshots/dashboard_mobile.png")

            await browser.close()
    finally:
        proc.terminate()

if __name__ == "__main__":
    os.makedirs("verification/screenshots", exist_ok=True)
    asyncio.run(verify_ui())
