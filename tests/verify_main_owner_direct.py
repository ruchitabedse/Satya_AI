import asyncio
from playwright.async_api import async_playwright
import os

async def verify_main_owner():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={'width': 1280, 'height': 800})

        # Navigate directly to Main Owner Guide
        print("Navigating to Main Owner Guide directly...")
        await page.goto("http://localhost:5000/?page=Main+Owner+Guide")
        await asyncio.sleep(5)

        # Verify page content
        content = await page.content()
        if "Main Owner Setup" in content:
            print("Successfully reached Main Owner Guide page.")
        else:
            print("Failed to reach Main Owner Guide page content.")

        await page.screenshot(path="direct_main_owner.png")

        # Verify specific elements from main_owner_copy.md
        if "Take command of your AI workforce" in content:
            print("Found value proposition.")
        if "3-Step Setup Guide" in content:
            print("Found 3-step setup guide.")
        if "Frequently Asked Questions" in content:
            print("Found FAQ section.")
        if "What to Expect" in content:
            print("Found checklist section.")

        # Try to click Finalize Setup
        try:
            # Look for button in the main area
            finalize_btn = page.locator("button:has-text('Finalize Setup')")
            if await finalize_btn.count() > 0:
                await finalize_btn.click()
                await asyncio.sleep(2)
                await page.screenshot(path="setup_finalized_success.png")
                print("Clicked Finalize Setup successfully.")
            else:
                print("Could not find Finalize Setup button.")
        except Exception as e:
            print(f"Error clicking button: {e}")

        # Go back to Dashboard
        print("Navigating back to Dashboard...")
        await page.goto("http://localhost:5000/?page=Dashboard")
        await asyncio.sleep(5)
        await page.screenshot(path="dashboard_v2.png")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(verify_main_owner())
