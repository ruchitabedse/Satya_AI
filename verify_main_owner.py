import asyncio
from playwright.async_api import async_playwright
import os

async def verify():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        try:
            # Test Dashboard
            print("Navigating to Dashboard...")
            await page.goto("http://localhost:5000")
            await page.wait_for_timeout(5000)
            os.makedirs("verification", exist_ok=True)
            await page.screenshot(path="verification/dashboard_optimized.png")

            # Navigate to Main Owner page via Sidebar
            print("Navigating to Main Owner page...")
            await page.locator('[data-testid="stSidebar"] p').get_by_text("Main Owner").first.click()
            await page.wait_for_timeout(5000)
            await page.screenshot(path="verification/main_owner_onboarding_optimized.png")

            # Verify we are on the right page
            header = page.locator('.hero-header')
            header_text = await header.inner_text()
            print(f"Page Header: {header_text}")

            # Click Complete Setup button
            print("Clicking Complete Setup button...")
            await page.get_by_role("button", name="Complete Setup Onboarding").click()
            await page.wait_for_timeout(2000)
            await page.screenshot(path="verification/main_owner_setup_complete.png")

            # Check analytics log
            if os.path.exists("satya_data/analytics/events.log"):
                with open("satya_data/analytics/events.log", "r") as f:
                    logs = f.readlines()
                    print(f"Last 5 analytics events:")
                    for line in logs[-5:]:
                        print(line.strip())

            print("Verification complete.")
        except Exception as e:
            print(f"Error: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(verify())
