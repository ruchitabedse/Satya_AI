import asyncio
from playwright.async_api import async_playwright
import os

async def verify_ui():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context(viewport={'width': 1280, 'height': 800})
        page = await context.new_page()

        # 1. Dashboard View
        print("Taking Dashboard screenshot...")
        await page.goto("http://localhost:8501")
        await asyncio.sleep(5)  # Wait for Streamlit to render
        os.makedirs("verification/screenshots", exist_ok=True)
        await page.screenshot(path="verification/screenshots/dashboard.png", full_page=True)

        # 2. Main Owner Guide View
        print("Taking Main Owner Guide screenshot...")
        # Navigation via radio button
        await page.get_by_text("Main Owner Guide").click()
        await asyncio.sleep(3)
        await page.screenshot(path="verification/screenshots/main_owner_guide.png", full_page=True)

        # 3. Verify mobile tile in sidebar
        print("Checking sidebar...")
        sidebar = page.locator('[data-testid="stSidebar"]')
        await sidebar.screenshot(path="verification/screenshots/sidebar.png")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(verify_ui())
