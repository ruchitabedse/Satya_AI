import asyncio
from playwright.async_api import async_playwright
import os

async def verify():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()

        # Navigate to Dashboard
        await page.goto("http://localhost:5000")
        await page.wait_for_timeout(3000)

        # Take screenshot of Dashboard with Hero and Compact cards
        await page.screenshot(path="verification/dashboard_main_owner.png", full_page=True)
        print("Captured dashboard_main_owner.png")

        # Click on Hero card (which should navigate to Main Owner Guide and log event)
        hero_card = page.locator(".hero-card")
        await hero_card.click()
        await page.wait_for_timeout(2000)

        # Take screenshot of Main Owner Guide page
        await page.screenshot(path="verification/guide_page.png", full_page=True)
        print("Captured guide_page.png")

        # Check if analytics event was logged
        if os.path.exists("satya_data/analytics/events.log"):
            with open("satya_data/analytics/events.log", "r") as f:
                logs = f.read()
                print("Analytics logs:")
                print(logs)
        else:
            print("No analytics log found yet.")

        await browser.close()

if __name__ == "__main__":
    os.makedirs("verification", exist_ok=True)
    asyncio.run(verify())
