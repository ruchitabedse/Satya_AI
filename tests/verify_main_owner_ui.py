import asyncio
import os
import subprocess
import time
from playwright.async_api import async_playwright

async def run_verification():
    # Start streamlit server
    server_process = subprocess.Popen(
        ["uv", "run", "streamlit", "run", "app.py", "--server.port", "8502", "--server.headless", "true"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    # Wait for server to start
    print("Waiting for server to start...")
    time.sleep(15)

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        context = await browser.new_context()
        page = await context.new_page()

        try:
            # 1. Check Dashboard
            print("Checking Dashboard...")
            await page.goto("http://localhost:8502")
            await page.wait_for_load_state("networkidle")
            await page.wait_for_timeout(5000) # Additional wait for Streamlit's async rendering

            # Print page content for debugging if needed
            content = await page.content()
            print(f"Page content length: {len(content)}")

            # Look for hero card
            hero_headlines = ["Master Your AI Fleet", "Unified Control Starts Here"]
            found_hero = False
            for headline in hero_headlines:
                # Use a more flexible locator
                if await page.locator(f"text={headline}").count() > 0:
                    print(f"Found Hero Headline: {headline}")
                    found_hero = True
                    break

            if not found_hero:
                print("Dumping text content for debugging:")
                text_content = await page.evaluate("() => document.body.innerText")
                print(text_content[:1000])

            assert found_hero, "Hero headline not found on Dashboard"

            # Check for Compact Card in Dashboard (right column)
            compact_headlines = ["Secure Your Workspace", "Enable Owner Oversight"]
            found_compact = False
            for headline in compact_headlines:
                if await page.locator(f"text={headline}").count() > 0:
                    print(f"Found Compact Headline: {headline}")
                    found_compact = True
                    break
            assert found_compact, "Compact headline not found on Dashboard"

            # 2. Check Sidebar Mobile Tile
            print("Checking Sidebar Mobile Tile...")
            sidebar = page.locator('[data-testid="stSidebar"]')
            mobile_headlines = ["Main Owner Setup", "Control Center"]
            found_mobile = False
            for headline in mobile_headlines:
                if await sidebar.locator(f"text={headline}").count() > 0:
                    print(f"Found Mobile Headline in Sidebar: {headline}")
                    found_mobile = True
                    break
            assert found_mobile, "Mobile headline not found in Sidebar"

            # 3. Navigate to Main Owner Guide
            print("Navigating to Main Owner Guide...")
            # Click the "Main Owner Guide" radio in sidebar
            # Note: The radio label in sidebar is "Main Owner Guide"
            await sidebar.get_by_text("Main Owner Guide", exact=True).click()
            await page.wait_for_timeout(3000)

            # Verify Main Owner Page Content
            assert await page.locator("text=Main Owner Setup").count() > 0, "Main Owner Setup title not found"
            assert await page.locator("text=Feature Summary").count() > 0, "Feature Summary not found"
            assert await page.locator("text=3-Step Setup Guide").count() > 0, "3-Step Setup Guide not found"
            assert await page.locator("text=Frequently Asked Questions").count() > 0, "FAQ not found"

            # Verify "Finalize Setup" button
            finalize_btn = page.get_by_role("button", name="Finalize Setup")
            assert await finalize_btn.is_visible(), "Finalize Setup button not found"

            # Click Finalize Setup and check success message
            await finalize_btn.click()
            await page.wait_for_timeout(2000)
            assert await page.locator("text=Main Owner setup finalized").count() > 0, "Success message not found after finalization"

            print("Verification Successful!")

            # Take a screenshot for records
            os.makedirs("screenshots", exist_ok=True)
            await page.screenshot(path="screenshots/main_owner_verification.png")
            print("Screenshot saved to screenshots/main_owner_verification.png")

        except Exception as e:
            print(f"Verification Failed: {e}")
            # Take a screenshot on failure
            os.makedirs("screenshots", exist_ok=True)
            await page.screenshot(path="screenshots/verification_failure.png")
            raise e
        finally:
            await browser.close()
            server_process.terminate()

if __name__ == "__main__":
    asyncio.run(run_verification())
