import asyncio
from playwright.async_api import async_playwright

async def verify():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        try:
            await page.goto("http://localhost:5001")
            await page.wait_for_selector('[data-testid="stAppViewContainer"]')

            # 1. Check Dashboard and Cards
            await page.screenshot(path="final_dashboard.png")
            print("Dashboard captured.")

            # 2. Check Main Owner page
            await page.click("text=Main Owner")
            await page.wait_for_timeout(2000)
            await page.screenshot(path="final_main_owner.png")

            # 3. Check Success Feedback
            await page.click("button:has-text('Finalize Setup')")
            await page.wait_for_timeout(1000)
            await page.screenshot(path="final_success.png")
            print("Success feedback captured.")

        except Exception as e:
            print(f"Error during verification: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(verify())
